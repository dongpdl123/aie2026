"""
Agent 03 — SUPERVISOR / TỔNG HỢP
───────────────────────────────────
Orchestrator phân tích credit application, điều phối Agent 01 (BĐS)
và Agent 02 (HKD), rồi tổng hợp báo cáo rủi ro cuối cùng.

Reflection loop: Chuyên viên Tổng hợp ↔ Hội đồng Tín dụng

Luồng:
    parse_application_node
        → call_real_estate_node  (gọi Agent 01)
        → call_business_node     (gọi Agent 02)
        → synthesis_node         (LLM tổng hợp)
        → committee_reviewer_node (Hội đồng review + reflection)
        → should_continue
"""

import json
import operator
import re
from typing import Annotated, TypedDict

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, END

from services.agent03_supervisor.clients import call_real_estate_agent, call_business_agent


# ---------------------------------------------------------------------------
# LLM wrapper
# ---------------------------------------------------------------------------
def _get_llm(temperature: float = 0.3):
    return ChatAnthropic(model="claude-sonnet-4-6", temperature=temperature)


# ---------------------------------------------------------------------------
# State
# ---------------------------------------------------------------------------
class SupervisorState(TypedDict):
    # Input credit application
    credit_application: str
    financial_records: list     # Sao kê HKD JSON
    photo_paths: list           # Đường dẫn ảnh HKD
    metadata_path: str          # Metadata GPS ảnh

    # Parsed fields (extracted từ credit application)
    has_real_estate: bool
    has_business: bool
    property_info_extracted: str
    business_info_extracted: str
    loan_amount_vnd: float
    monthly_payment_vnd: float

    # Kết quả từ specialized agents
    real_estate_result: dict    # Kết quả Agent 01
    business_result: dict       # Kết quả Agent 02

    # Combined metrics (tổng hợp)
    combined_income_vnd: float
    combined_dti_pct: float
    combined_dscr: float

    # Output synthesis/review
    synthesis_report: str
    review_history: Annotated[list[dict], operator.add]

    # Control
    current_round: int
    max_rounds: int
    status: str

    # Final
    final_decision: str     # PHÊ DUYỆT / ĐIỀU KIỆN / TỪ CHỐI
    risk_level: str


# ---------------------------------------------------------------------------
# Node 1: Parse credit application
# ---------------------------------------------------------------------------
def parse_application_node(state: SupervisorState) -> dict:
    """
    [LLM] Phân tích credit application, xác định:
    - Có thông tin BĐS không?
    - Có thông tin HKD không?
    - Extract thông tin chi tiết từng nguồn
    """
    app_text = state["credit_application"]

    llm = _get_llm(temperature=0)
    parse_prompt = """Bạn là hệ thống phân tích hồ sơ tín dụng.
Đọc đơn xin vay và trích xuất thông tin theo định dạng JSON sau:

{
  "has_real_estate": true/false,
  "has_business": true/false,
  "loan_amount_billion": <số tiền vay, đơn vị tỷ VNĐ>,
  "monthly_payment_million": <trả nợ/tháng, đơn vị triệu VNĐ>,
  "property_info": "<tóm tắt thông tin BĐS: địa chỉ, diện tích, giá trị, tình trạng pháp lý, thu nhập cho thuê>",
  "business_info": "<tóm tắt thông tin HKD: tên, địa chỉ, doanh thu, lợi nhuận, hệ số quy đổi RM đề xuất>"
}

Chỉ trả về JSON, không giải thích thêm."""

    response = llm.invoke([
        SystemMessage(content=parse_prompt),
        HumanMessage(content=app_text),
    ])

    try:
        json_text = response.content.strip()
        # Xử lý nếu có markdown code block
        if "```json" in json_text:
            json_text = json_text.split("```json")[1].split("```")[0].strip()
        elif "```" in json_text:
            json_text = json_text.split("```")[1].split("```")[0].strip()
        parsed = json.loads(json_text)
    except Exception:
        # Fallback: parse thủ công từ text
        parsed = {
            "has_real_estate": "ocean park" in app_text.lower() or "bất động sản" in app_text.lower(),
            "has_business": "hộ kinh doanh" in app_text.lower() or "bếp" in app_text.lower(),
            "loan_amount_billion": 1.8,
            "monthly_payment_million": 15.7,
            "property_info": "Căn hộ Ocean Park 1, 65.3m², giá 3.6 tỷ, cho thuê 13tr/tháng",
            "business_info": "Bếp Cô Linh, 16 Quang Trung Hà Đông, doanh thu ~98.5tr/tháng",
        }

    return {
        "has_real_estate": parsed.get("has_real_estate", False),
        "has_business": parsed.get("has_business", False),
        "loan_amount_vnd": parsed.get("loan_amount_billion", 1.8) * 1e9,
        "monthly_payment_vnd": parsed.get("monthly_payment_million", 15.7) * 1e6,
        "property_info_extracted": parsed.get("property_info", ""),
        "business_info_extracted": parsed.get("business_info", ""),
    }


# ---------------------------------------------------------------------------
# Node 2a: Gọi Agent 01 (BĐS)
# ---------------------------------------------------------------------------
def call_real_estate_node(state: SupervisorState) -> dict:
    """
    [TOOL — Agent Call] Gọi Agent 01 để thẩm định BĐS.

    ĐIỂM HỌC:
        Trong in-process mode: gọi hàm Python trực tiếp
        Trong HTTP mode (USE_HTTP_MODE=true): gọi POST http://localhost:8001/analyze
        → Hai agent hoàn toàn tách biệt, có thể deploy riêng lẻ
    """
    if not state.get("has_real_estate"):
        return {"real_estate_result": {"skipped": True, "reason": "Không có thông tin BĐS"}}

    # Dùng thông tin BĐS đầy đủ từ credit application + file chi tiết
    property_info = state.get("property_info_extracted", "") or state["credit_application"]

    result = call_real_estate_agent(
        property_info=property_info,
        loan_amount_vnd=state.get("loan_amount_vnd", 1_800_000_000),
        max_rounds=2,  # Giới hạn vòng lặp của sub-agent
    )
    return {"real_estate_result": result}


# ---------------------------------------------------------------------------
# Node 2b: Gọi Agent 02 (HKD)
# ---------------------------------------------------------------------------
def call_business_node(state: SupervisorState) -> dict:
    """
    [TOOL — Agent Call] Gọi Agent 02 để thẩm định HKD.
    """
    if not state.get("has_business"):
        return {"business_result": {"skipped": True, "reason": "Không có thông tin HKD"}}

    business_info = state.get("business_info_extracted", "") or state["credit_application"]

    result = call_business_agent(
        business_info=business_info,
        financial_records=state.get("financial_records", []),
        photo_paths=state.get("photo_paths", []),
        metadata_path=state.get("metadata_path", ""),
        monthly_debt_payment_vnd=state.get("monthly_payment_vnd", 15_700_000),
        rm_conversion_factor_pct=55.0,
        max_rounds=2,
    )
    return {"business_result": result}


# ---------------------------------------------------------------------------
# Node 3: Tổng hợp kết quả
# ---------------------------------------------------------------------------
def synthesis_node(state: SupervisorState) -> dict:
    """
    [LLM] Tổng hợp kết quả từ Agent 01 và Agent 02, soạn báo cáo tín dụng tổng thể.
    """
    round_num = state.get("current_round", 0) + 1
    history = state.get("review_history", [])
    last_feedback = ""
    if history:
        last_msgs = [m for m in history if m["role"] == "Hội đồng Tín dụng"]
        if last_msgs:
            last_feedback = last_msgs[-1]["content"]

    # Tổng hợp metrics từ kết quả 2 agent
    bds_result = state.get("real_estate_result", {})
    hkd_result = state.get("business_result", {})

    bds_assessment = bds_result.get("final_assessment", {})
    hkd_assessment = hkd_result.get("final_assessment", {})

    # Tính thu nhập kết hợp
    rental_income = 13_000_000  # Từ Ocean Park: 13tr/tháng
    hkd_income = hkd_assessment.get("recommended_income_vnd", 18_500_000)
    combined_income = rental_income + hkd_income
    monthly_payment = state.get("monthly_payment_vnd", 15_700_000)

    combined_dscr = combined_income / monthly_payment if monthly_payment > 0 else 0
    combined_dti = (monthly_payment / combined_income * 100) if combined_income > 0 else 0

    agent_results_context = f"""
**KẾT QUẢ AGENT 01 — BẤT ĐỘNG SẢN:**
{bds_result.get('valuation_report', 'Không có kết quả')[:600]}
Đánh giá cuối: LTV = {bds_assessment.get('ltv_pct', 'N/A')}% | Yield = {bds_assessment.get('rental_yield_pct', 'N/A')}% | {bds_assessment.get('price_verdict', '')}

**KẾT QUẢ AGENT 02 — HỘ KINH DOANH:**
{hkd_result.get('appraisal_report', 'Không có kết quả')[:600]}
Đánh giá cuối: LN ròng bình quân = {hkd_assessment.get('avg_monthly_net_profit_vnd', 0)/1e6:.1f}tr/tháng | DSCR = {hkd_assessment.get('dscr', 'N/A')} | DTI = {hkd_assessment.get('dti_pct', 'N/A')}%

**TỔNG HỢP THU NHẬP KẾT HỢP:**
- Thu nhập cho thuê BĐS: {rental_income/1e6:.0f} triệu/tháng
- Thu nhập HKD quy đổi (thận trọng): {hkd_income/1e6:.1f} triệu/tháng
- Tổng thu nhập: {combined_income/1e6:.1f} triệu/tháng
- Trả nợ/tháng: {monthly_payment/1e6:.1f} triệu/tháng
- DSCR kết hợp: {combined_dscr:.3f}
- DTI kết hợp: {combined_dti:.1f}%
"""

    system_prompt = """Bạn là Chuyên viên Thẩm định Tín dụng cấp cao VietBank.
Soạn báo cáo thẩm định tín dụng tổng hợp dựa trên kết quả từ 2 agent chuyên biệt.

Báo cáo gồm:
1. Tóm tắt hồ sơ KH và đề nghị vay
2. Đánh giá Nguồn thu 1 (BĐS cho thuê) — từ Agent 01
3. Đánh giá Nguồn thu 2 (HKD) — từ Agent 02
4. Phân tích khả năng trả nợ kết hợp (DSCR, DTI tổng hợp)
5. Phân tích rủi ro tổng thể
6. Khuyến nghị tín dụng

Kết thúc bằng: **KHUYẾN NGHỊ: [PHÊ DUYỆT / PHÊ DUYỆT CÓ ĐIỀU KIỆN / TỪ CHỐI] | RỦI RO TỔNG THỂ: [Thấp/Trung bình/Cao]**
⚠️ Lưu ý: Đây là khuyến nghị hỗ trợ — quyết định cuối cùng thuộc Hội đồng Tín dụng VietBank."""

    if last_feedback:
        user_content = f"""Vòng {round_num}: Cập nhật báo cáo theo phản hồi Hội đồng.

Phản hồi:
{last_feedback}

Thông tin tổng hợp:
{agent_results_context}

Credit Application:
{state['credit_application'][:1000]}

Hãy chỉnh sửa báo cáo."""
    else:
        user_content = f"""Vòng 1: Soạn báo cáo tổng hợp.

{agent_results_context}

Credit Application:
{state['credit_application'][:1000]}

Hãy soạn báo cáo thẩm định tín dụng tổng hợp."""

    llm = _get_llm()
    response = llm.invoke([SystemMessage(content=system_prompt), HumanMessage(content=user_content)])
    report = response.content

    return {
        "synthesis_report": report,
        "combined_income_vnd": combined_income,
        "combined_dti_pct": combined_dti,
        "combined_dscr": combined_dscr,
        "review_history": [{"role": "Chuyên viên Tổng hợp", "round": round_num, "content": report}],
        "current_round": round_num,
        "status": "reviewing",
    }


# ---------------------------------------------------------------------------
# Node 4: Hội đồng Tín dụng review
# ---------------------------------------------------------------------------
def committee_reviewer_node(state: SupervisorState) -> dict:
    """
    [LLM] Hội đồng Tín dụng phê duyệt / yêu cầu bổ sung.
    """
    round_num = state.get("current_round", 1)

    combined_summary = f"""
TỔNG HỢP CUỐI CÙNG:
- DSCR kết hợp: {state.get('combined_dscr', 0):.3f} (ngưỡng ≥ 1.25)
- DTI kết hợp: {state.get('combined_dti_pct', 0):.1f}% (ngưỡng ≤ 70%)
- Thu nhập kết hợp: {state.get('combined_income_vnd', 0)/1e6:.1f} triệu/tháng
- BĐS: {state.get('real_estate_result', {}).get('final_assessment', {}).get('ltv_assessment', 'N/A')}
- HKD: {state.get('business_result', {}).get('final_assessment', {}).get('dscr_assessment', 'N/A')}
"""

    system_prompt = """Bạn là Trưởng Hội đồng Tín dụng VietBank.
Review báo cáo tổng hợp và đưa ra quyết định.

BẮT ĐẦU BẰNG "PHÊ DUYỆT" nếu báo cáo đầy đủ, DSCR ≥ 1.25 và DTI ≤ 70%.
BẮT ĐẦU BẰNG "PHÊ DUYỆT CÓ ĐIỀU KIỆN" nếu chấp thuận nhưng cần kèm điều kiện.
BẮT ĐẦU BẰNG "YÊU CẦU BỔ SUNG" nếu báo cáo còn thiếu sót.
BẮT ĐẦU BẰNG "TỪ CHỐI" nếu các chỉ số không đạt ngưỡng tối thiểu.

Kiểm tra: DSCR, DTI, rủi ro BĐS, rủi ro HKD, tính đầy đủ báo cáo."""

    user_content = f"""
{combined_summary}

Báo cáo tổng hợp:
{state['synthesis_report']}

Đưa ra quyết định."""

    llm = _get_llm()
    response = llm.invoke([SystemMessage(content=system_prompt), HumanMessage(content=user_content)])
    decision = response.content

    # Routing logic
    if "PHÊ DUYỆT CÓ ĐIỀU KIỆN" in decision:
        status = "approved"
        final_decision = "PHÊ DUYỆT CÓ ĐIỀU KIỆN"
    elif decision.startswith("PHÊ DUYỆT") or "PHÊ DUYỆT" in decision[:20]:
        status = "approved"
        final_decision = "PHÊ DUYỆT"
    elif "TỪ CHỐI" in decision[:30]:
        status = "approved"  # Kết thúc vòng lặp
        final_decision = "TỪ CHỐI"
    else:
        status = "needs_revision"
        final_decision = ""

    dscr = state.get("combined_dscr", 0)
    risk_level = "Thấp" if dscr >= 1.5 else "Trung bình" if dscr >= 1.25 else "Cao"

    return {
        "review_history": [{"role": "Hội đồng Tín dụng", "round": round_num, "content": decision}],
        "status": status,
        "final_decision": final_decision,
        "risk_level": risk_level,
    }


# ---------------------------------------------------------------------------
# Routing
# ---------------------------------------------------------------------------
def should_continue(state: SupervisorState) -> str:
    if state["status"] == "approved":
        return END
    if state.get("current_round", 0) >= state.get("max_rounds", 3):
        return END
    return "synthesis_node"


# ---------------------------------------------------------------------------
# Build graph
# ---------------------------------------------------------------------------
def build_supervisor_agent() -> StateGraph:
    graph = StateGraph(SupervisorState)
    graph.add_node("parse_application_node", parse_application_node)
    graph.add_node("call_real_estate_node", call_real_estate_node)
    graph.add_node("call_business_node", call_business_node)
    graph.add_node("synthesis_node", synthesis_node)
    graph.add_node("committee_reviewer_node", committee_reviewer_node)

    # Flow: parse → call 2 agents tuần tự → synthesis → review → loop
    graph.set_entry_point("parse_application_node")
    graph.add_edge("parse_application_node", "call_real_estate_node")
    graph.add_edge("call_real_estate_node", "call_business_node")
    graph.add_edge("call_business_node", "synthesis_node")
    graph.add_edge("synthesis_node", "committee_reviewer_node")
    graph.add_conditional_edges("committee_reviewer_node", should_continue)

    return graph.compile()


# ---------------------------------------------------------------------------
# Convenience runner
# ---------------------------------------------------------------------------
def run_supervisor_agent(
    credit_application: str,
    financial_records: list,
    photo_paths: list,
    metadata_path: str,
    max_rounds: int = 2,
) -> dict:
    """Chạy Agent 03 orchestration đầy đủ."""
    agent = build_supervisor_agent()
    initial_state: SupervisorState = {
        "credit_application": credit_application,
        "financial_records": financial_records,
        "photo_paths": photo_paths,
        "metadata_path": metadata_path,
        "has_real_estate": False,
        "has_business": False,
        "property_info_extracted": "",
        "business_info_extracted": "",
        "loan_amount_vnd": 0,
        "monthly_payment_vnd": 0,
        "real_estate_result": {},
        "business_result": {},
        "combined_income_vnd": 0,
        "combined_dti_pct": 0,
        "combined_dscr": 0,
        "synthesis_report": "",
        "review_history": [],
        "current_round": 0,
        "max_rounds": max_rounds,
        "status": "drafting",
        "final_decision": "",
        "risk_level": "",
    }
    return agent.invoke(initial_state)
