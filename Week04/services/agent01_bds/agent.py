"""
Agent 01 — BẤT ĐỘNG SẢN
────────────────────────
Reflection loop: Chuyên viên Định giá ↔ Kiểm soát viên BĐS

Luồng:
    valuator_node  → appraiser_reviewer_node → should_continue
                   ↑___________________________|  (vòng lặp nếu YÊU CẦU BỔ SUNG)
"""

import operator
from typing import Annotated, TypedDict, Any

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, END

from services.agent01_bds.tools import (
    search_bds_market_price,
    calculate_price_per_sqm,
    calculate_ltv,
    estimate_rental_yield,
    compare_declared_vs_market,
)

# ---------------------------------------------------------------------------
# LLM wrapper — đổi provider chỉ sửa 1 chỗ
# ---------------------------------------------------------------------------
def _get_llm():
    return ChatAnthropic(model="claude-sonnet-4-6", temperature=0.3)


# ---------------------------------------------------------------------------
# State
# ---------------------------------------------------------------------------
class RealEstateState(TypedDict):
    # Input (bất biến)
    property_info: str          # Toàn bộ thông tin BĐS từ credit application
    loan_amount_vnd: float      # Số tiền vay

    # Kết quả tools (populated bởi reviewer trước khi LLM viết phản hồi)
    market_data: dict           # search_bds_market_price result
    ltv_data: dict              # calculate_ltv result
    yield_data: dict            # estimate_rental_yield result
    comparison_data: dict       # compare_declared_vs_market result

    # Output RM/Reviewer
    valuation_report: str                                   # Báo cáo định giá (RM viết)
    review_history: Annotated[list[dict], operator.add]     # Lịch sử trao đổi (append)

    # Control flow
    current_round: int
    max_rounds: int
    status: str     # drafting | reviewing | approved | needs_revision

    # Final output
    final_assessment: dict


# ---------------------------------------------------------------------------
# Node 1: Chuyên viên Định giá (Valuator)
# ---------------------------------------------------------------------------
def valuator_node(state: RealEstateState) -> dict:
    """
    [LLM] Chuyên viên định giá BĐS soạn / chỉnh sửa báo cáo định giá.
    """
    round_num = state.get("current_round", 0) + 1
    history = state.get("review_history", [])
    last_feedback = ""
    if history:
        last_reviewer_msgs = [m for m in history if m["role"] == "Kiểm soát viên BĐS"]
        if last_reviewer_msgs:
            last_feedback = last_reviewer_msgs[-1]["content"]

    # Chuẩn bị context tools đã chạy (nếu có — lần đầu chưa có)
    market_data = state.get("market_data", {})
    ltv_data = state.get("ltv_data", {})
    yield_data = state.get("yield_data", {})
    comparison_data = state.get("comparison_data", {})

    tools_context = ""
    if market_data:
        tools_context = f"""
**Dữ liệu thị trường (đã tính):**
- Giá/m² thị trường: {market_data.get('price_per_sqm_min_trieu')}–{market_data.get('price_per_sqm_max_trieu')} triệu/m²
- Giá trị ước tính: {market_data.get('estimated_value_min_vnd', 0)/1e9:.2f}–{market_data.get('estimated_value_max_vnd', 0)/1e9:.2f} tỷ VNĐ
- Xu hướng: {market_data.get('price_trend')} (Nguồn: {market_data.get('source')})

**LTV:**
- LTV: {ltv_data.get('ltv_pct')}% — {ltv_data.get('assessment')}

**Yield cho thuê:**
- Gross yield: {yield_data.get('gross_yield_pct')}%/năm — {yield_data.get('assessment')}

**So sánh giá khai báo vs thị trường:**
- {comparison_data.get('verdict')}
- Lệch: {comparison_data.get('deviation_pct')}% so với trung bình thị trường
"""

    system_prompt = """Bạn là Chuyên viên Định giá Bất động sản của VietBank.
Nhiệm vụ: soạn báo cáo định giá chuyên nghiệp, khách quan, dựa trên dữ liệu thực tế.

Báo cáo cần có:
1. Tóm tắt tài sản (địa chỉ, diện tích, tình trạng pháp lý)
2. Phân tích giá thị trường (so sánh giá khai báo vs thị trường)
3. Đánh giá LTV và tính thanh khoản
4. Đánh giá thu nhập cho thuê (yield)
5. Kết luận: giá trị thẩm định đề xuất + mức độ rủi ro

Kết thúc báo cáo bằng dòng: **KẾT LUẬN: [GIÁ TRỊ THẨM ĐỊNH ĐỀ XUẤT: X tỷ VNĐ | RỦI RO: Thấp/Trung bình/Cao]**"""

    if last_feedback:
        user_content = f"""Đây là vòng thẩm định số {round_num}.

Phản hồi từ Kiểm soát viên:
{last_feedback}

Thông tin BĐS:
{state['property_info']}
{tools_context}

Hãy chỉnh sửa báo cáo định giá theo phản hồi trên."""
    else:
        user_content = f"""Vòng thẩm định đầu tiên.

Thông tin BĐS:
{state['property_info']}
{tools_context}

Hãy soạn báo cáo định giá chi tiết."""

    llm = _get_llm()
    response = llm.invoke([SystemMessage(content=system_prompt), HumanMessage(content=user_content)])
    report = response.content

    return {
        "valuation_report": report,
        "review_history": [{"role": "Chuyên viên Định giá", "round": round_num, "content": report}],
        "current_round": round_num,
        "status": "reviewing",
    }


# ---------------------------------------------------------------------------
# Node 2: Kiểm soát viên BĐS (Reviewer)
# ---------------------------------------------------------------------------
def appraiser_reviewer_node(state: RealEstateState) -> dict:
    """
    [TOOLS + LLM] Kiểm soát viên:
        1. Chạy các công cụ Python để lấy số liệu chính xác
        2. LLM đọc số liệu → viết phản hồi/phê duyệt
    """
    import re

    # ---- Bước 1: Trích thông tin từ property_info ----
    # Trong demo: parse đơn giản từ text (thực tế dùng structured JSON)
    prop = state["property_info"]

    # Tìm giá trị khai báo, diện tích (fallback về số hợp lý nếu không parse được)
    declared_value = 3_600_000_000  # từ bds_ocean_park_kh021.md
    area_sqm = 65.3
    monthly_rental = 13_000_000
    project_name = "Ocean Park 1"

    # Parse nếu có pattern trong text
    for line in prop.split("\n"):
        if "diện tích" in line.lower() and "m²" in line.lower():
            nums = re.findall(r"[\d,\.]+", line.replace(",", ""))
            for n in nums:
                try:
                    v = float(n)
                    if 20 < v < 500:
                        area_sqm = v
                        break
                except:
                    pass
        if "giá trị" in line.lower() and "tỷ" in line.lower():
            nums = re.findall(r"[\d,\.]+", line)
            for n in nums:
                try:
                    v = float(n.replace(",", ""))
                    if 0.5 < v < 100:
                        declared_value = v * 1_000_000_000
                        break
                except:
                    pass
        if "cho thuê" in line.lower() and ("triệu" in line.lower() or "vnd" in line.lower()):
            nums = re.findall(r"[\d,\.]+", line)
            for n in nums:
                try:
                    v = float(n.replace(",", ""))
                    if 3 < v < 100:
                        monthly_rental = v * 1_000_000
                        break
                except:
                    pass
        if any(p in line.lower() for p in ["ocean park", "the sholi", "vinhomes"]):
            for pname in ["Ocean Park 1", "Vinhomes Ocean Park", "The Sholi"]:
                if pname.lower() in line.lower():
                    project_name = pname
                    break

    # ---- Bước 2: Chạy tools Python ----
    market_data = search_bds_market_price(project_name, area_sqm)
    price_per_sqm_data = calculate_price_per_sqm(declared_value, area_sqm)
    ltv_data = calculate_ltv(declared_value, state["loan_amount_vnd"])
    yield_data = estimate_rental_yield(area_sqm, declared_value, monthly_rental)
    comparison_data = compare_declared_vs_market(
        declared_value,
        market_data["estimated_value_min_vnd"],
        market_data["estimated_value_max_vnd"],
    )

    # ---- Bước 3: LLM viết phản hồi dựa trên số liệu ----
    metrics_text = f"""
**KẾT QUẢ CÔNG CỤ KIỂM TRA (Python — không phụ thuộc LLM):**

[1] Giá thị trường ({project_name}, {area_sqm}m²):
    • Dải giá: {market_data['price_per_sqm_min_trieu']}–{market_data['price_per_sqm_max_trieu']} triệu/m²
    • Giá trị ước tính: {market_data['estimated_value_min_vnd']/1e9:.2f}–{market_data['estimated_value_max_vnd']/1e9:.2f} tỷ VNĐ
    • Nguồn: {market_data['source']}

[2] Giá khai báo: {price_per_sqm_data['price_per_sqm_trieu']} triệu/m² ({declared_value/1e9:.2f} tỷ)
    → So sánh: {comparison_data['verdict']} (lệch {comparison_data['deviation_pct']:+.1f}%)
    → Giá trị thận trọng đề xuất: {comparison_data['conservative_value_vnd']/1e9:.2f} tỷ

[3] LTV (theo giá khai báo):
    • LTV: {ltv_data['ltv_pct']}% — {ltv_data['assessment']}

[4] Rental Yield:
    • Gross yield: {yield_data['gross_yield_pct']}%/năm (Net: {yield_data['net_yield_pct']}%)
    • Đánh giá: {yield_data['assessment']}
    • Giá thuê/m²: {yield_data['rental_rate_per_sqm']:,.0f} VNĐ/m²/tháng
"""

    system_prompt = """Bạn là Kiểm soát viên Bất động sản cấp cao của VietBank.
Nhiệm vụ: review báo cáo định giá của Chuyên viên dựa trên số liệu công cụ đã tính sẵn.

Nếu báo cáo chính xác và đầy đủ: BẮT ĐẦU PHẢN HỒI BẰNG "PHÊ DUYỆT"
Nếu cần chỉnh sửa: BẮT ĐẦU PHẢN HỒI BẰNG "YÊU CẦU BỔ SUNG"

Các điểm cần kiểm tra:
- Giá thẩm định có nhất quán với dữ liệu thị trường?
- LTV có trong ngưỡng?
- Yield cho thuê có hợp lý?
- Đã phân tích rủi ro đầy đủ chưa?"""

    user_content = f"""
{metrics_text}

Báo cáo của Chuyên viên Định giá:
{state['valuation_report']}

Hãy review và đưa ra phản hồi."""

    llm = _get_llm()
    response = llm.invoke([SystemMessage(content=system_prompt), HumanMessage(content=user_content)])
    feedback = response.content

    # ---- Routing logic (string match, không gọi LLM thêm) ----
    status = "approved" if "PHÊ DUYỆT" in feedback else "needs_revision"

    round_num = state.get("current_round", 1)

    # ---- Final assessment nếu phê duyệt ----
    final_assessment = {}
    if status == "approved":
        final_assessment = {
            "approved_value_vnd": comparison_data["recommended_appraisal_vnd"],
            "conservative_value_vnd": comparison_data["conservative_value_vnd"],
            "ltv_pct": ltv_data["ltv_pct"],
            "ltv_assessment": ltv_data["assessment"],
            "rental_yield_pct": yield_data["gross_yield_pct"],
            "rental_assessment": yield_data["assessment"],
            "price_verdict": comparison_data["verdict"],
            "rounds_completed": round_num,
        }

    return {
        "market_data": market_data,
        "ltv_data": ltv_data,
        "yield_data": yield_data,
        "comparison_data": comparison_data,
        "review_history": [{"role": "Kiểm soát viên BĐS", "round": round_num, "content": feedback, "metrics": metrics_text}],
        "status": status,
        "final_assessment": final_assessment,
    }


# ---------------------------------------------------------------------------
# Conditional routing
# ---------------------------------------------------------------------------
def should_continue(state: RealEstateState) -> str:
    if state["status"] == "approved":
        return END
    if state.get("current_round", 0) >= state.get("max_rounds", 3):
        return END
    return "valuator_node"


# ---------------------------------------------------------------------------
# Build graph
# ---------------------------------------------------------------------------
def build_real_estate_agent() -> StateGraph:
    graph = StateGraph(RealEstateState)
    graph.add_node("valuator_node", valuator_node)
    graph.add_node("appraiser_reviewer_node", appraiser_reviewer_node)
    graph.set_entry_point("valuator_node")
    graph.add_edge("valuator_node", "appraiser_reviewer_node")
    graph.add_conditional_edges("appraiser_reviewer_node", should_continue)
    return graph.compile()


# ---------------------------------------------------------------------------
# Convenience runner
# ---------------------------------------------------------------------------
def run_real_estate_agent(property_info: str, loan_amount_vnd: float, max_rounds: int = 3) -> dict:
    """
    Chạy Agent 01 và trả về kết quả đầy đủ.

    Args:
        property_info: Mô tả BĐS (từ credit application hoặc file bds_*.md)
        loan_amount_vnd: Số tiền vay (VNĐ)
        max_rounds: Số vòng reflection tối đa

    Returns:
        State cuối cùng của agent
    """
    agent = build_real_estate_agent()
    initial_state: RealEstateState = {
        "property_info": property_info,
        "loan_amount_vnd": loan_amount_vnd,
        "market_data": {},
        "ltv_data": {},
        "yield_data": {},
        "comparison_data": {},
        "valuation_report": "",
        "review_history": [],
        "current_round": 0,
        "max_rounds": max_rounds,
        "status": "drafting",
        "final_assessment": {},
    }
    return agent.invoke(initial_state)
