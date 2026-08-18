"""
Agent 02 — HỘ KINH DOANH
─────────────────────────
Reflection loop: Chuyên viên RM ↔ Kiểm soát Rủi ro Tín dụng

Điểm đặc biệt so với bài 07/08:
    - Sub-agent phân tích ảnh (Claude Vision)
    - Stress test hệ số quy đổi: 55% (RM đề xuất) vs 40% (thận trọng)
    - Xác minh GPS ảnh khớp địa chỉ khai báo

Luồng:
    analyst_node  → credit_risk_reviewer_node → should_continue
                 ↑__________________________|  (vòng lặp nếu YÊU CẦU BỔ SUNG)
"""

import json
import operator
from pathlib import Path
from typing import Annotated, TypedDict, Optional

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, END

from services.agent02_hkd.tools import (
    calculate_monthly_profit,
    calculate_revenue_volatility,
    calculate_dscr,
    calculate_dti,
    calculate_income_with_conversion_factor,
    verify_location_match,
)
from services.agent02_hkd.vision import analyze_business_photos, load_photo_metadata


# ---------------------------------------------------------------------------
# LLM wrapper
# ---------------------------------------------------------------------------
def _get_llm():
    return ChatAnthropic(model="claude-sonnet-4-6", temperature=0.3)


# ---------------------------------------------------------------------------
# State
# ---------------------------------------------------------------------------
class BusinessAppraisalState(TypedDict):
    # Input (bất biến)
    business_info: str          # Thông tin HKD từ credit application
    financial_records: list     # Sao kê JSON (monthly_records)
    photo_paths: list           # Đường dẫn ảnh
    metadata_path: str          # Đường dẫn metadata.json
    monthly_debt_payment_vnd: float
    rm_conversion_factor_pct: float  # Hệ số quy đổi RM đề xuất (vd: 55.0)

    # Kết quả sub-agents và tools
    photo_analysis: dict        # Kết quả Claude Vision
    location_verification: dict # Kết quả GPS matching
    financial_metrics: dict     # Tất cả chỉ số tài chính
    income_conversion: dict     # Quy đổi thu nhập HKD

    # Output RM/Reviewer
    appraisal_report: str
    review_history: Annotated[list[dict], operator.add]

    # Control
    current_round: int
    max_rounds: int
    status: str

    # Final
    final_assessment: dict


# ---------------------------------------------------------------------------
# Node 1: Chuyên viên RM soạn báo cáo thẩm định HKD
# ---------------------------------------------------------------------------
def analyst_node(state: BusinessAppraisalState) -> dict:
    """
    [LLM] RM soạn / chỉnh sửa báo cáo thẩm định HKD.
    Tools đã chạy ở reviewer round trước sẽ được truyền vào context.
    """
    round_num = state.get("current_round", 0) + 1
    history = state.get("review_history", [])
    last_feedback = ""
    if history:
        last_reviewer_msgs = [m for m in history if m["role"] == "Kiểm soát Rủi ro"]
        if last_reviewer_msgs:
            last_feedback = last_reviewer_msgs[-1]["content"]

    # Context từ tools (nếu đã chạy round trước)
    metrics = state.get("financial_metrics", {})
    income_conv = state.get("income_conversion", {})
    photo_result = state.get("photo_analysis", {})
    loc_verify = state.get("location_verification", {})

    tools_context = ""
    if metrics:
        profit_data = metrics.get("profit", {})
        vol_data = metrics.get("volatility", {})
        dscr_55 = metrics.get("dscr_at_rm_factor", {})
        dscr_40 = metrics.get("dscr_at_conservative", {})
        dti_55 = metrics.get("dti_at_rm_factor", {})
        dti_40 = metrics.get("dti_at_conservative", {})

        tools_context = f"""
**SỐ LIỆU ĐÃ TÍNH (Python tools — không phụ thuộc LLM):**

📊 Lợi nhuận:
- Bình quân: {profit_data.get('avg_monthly_profit_vnd', 0)/1e6:.1f} triệu/tháng
- Min/Max: {profit_data.get('min_monthly_profit_vnd', 0)/1e6:.1f} / {profit_data.get('max_monthly_profit_vnd', 0)/1e6:.1f} triệu
- Biên LN bình quân: {profit_data.get('avg_profit_margin_pct', 0):.1f}%

📈 Biến động doanh thu:
- CV%: {vol_data.get('cv_pct', 0):.1f}% — {vol_data.get('assessment', '')}

💰 Quy đổi thu nhập:
- Hệ số RM ({income_conv.get('rm_proposed_factor_pct')}%): {income_conv.get('income_at_rm_factor_vnd', 0)/1e6:.1f} triệu/tháng
- Hệ số thận trọng (40%): {income_conv.get('income_at_40pct_conservative_vnd', 0)/1e6:.1f} triệu/tháng

📉 DSCR (hệ số {income_conv.get('rm_proposed_factor_pct')}%): {dscr_55.get('dscr', 0):.3f} — {dscr_55.get('assessment', '')}
📉 DSCR (hệ số 40%): {dscr_40.get('dscr', 0):.3f} — {dscr_40.get('assessment', '')}
📊 DTI (hệ số {income_conv.get('rm_proposed_factor_pct')}%): {dti_55.get('dti_pct', 0):.1f}% — {dti_55.get('assessment', '')}
📊 DTI (hệ số 40%): {dti_40.get('dti_pct', 0):.1f}% — {dti_40.get('assessment', '')}
"""

    photo_context = ""
    if photo_result.get("analysis"):
        loc_match = loc_verify.get("verdict", "Chưa kiểm tra")
        photo_context = f"""
📷 Kết quả phân tích ảnh thực địa:
{photo_result['analysis'][:800]}...

📍 Xác minh GPS: {loc_match} (khoảng cách: {loc_verify.get('distance_m', 'N/A')}m)
"""

    system_prompt = """Bạn là Chuyên viên RM VietBank phụ trách thẩm định hộ kinh doanh.
Soạn báo cáo thẩm định HKD chuyên nghiệp, có số liệu cụ thể.

Báo cáo cần có:
1. Mô tả cơ sở kinh doanh (tên, địa điểm, lĩnh vực)
2. Phân tích sao kê tài chính (doanh thu, lợi nhuận, biến động)
3. Đánh giá hệ số quy đổi thu nhập HKD đề xuất
4. Kết quả phân tích ảnh thực địa (tóm tắt)
5. DSCR và DTI ở cả 2 kịch bản (hệ số RM và hệ số thận trọng 40%)
6. Đánh giá rủi ro tổng thể

Kết thúc bằng: **KẾT LUẬN: [THU NHẬP HKD ĐỀ XUẤT QUY ĐỔI: X triệu/tháng | RỦI RO: Thấp/Trung bình/Cao]**"""

    if last_feedback:
        user_content = f"""Vòng {round_num}: Chỉnh sửa theo phản hồi của Kiểm soát Rủi ro.

Phản hồi:
{last_feedback}

Thông tin HKD:
{state['business_info']}
{tools_context}
{photo_context}

Hãy chỉnh sửa báo cáo."""
    else:
        user_content = f"""Vòng 1: Soạn báo cáo thẩm định HKD.

Thông tin HKD:
{state['business_info']}
{tools_context}
{photo_context}

Hãy soạn báo cáo thẩm định chi tiết."""

    llm = _get_llm()
    response = llm.invoke([SystemMessage(content=system_prompt), HumanMessage(content=user_content)])
    report = response.content

    return {
        "appraisal_report": report,
        "review_history": [{"role": "Chuyên viên RM", "round": round_num, "content": report}],
        "current_round": round_num,
        "status": "reviewing",
    }


# ---------------------------------------------------------------------------
# Node 2: Kiểm soát Rủi ro Tín dụng
# ---------------------------------------------------------------------------
def credit_risk_reviewer_node(state: BusinessAppraisalState) -> dict:
    """
    [TOOLS + SUB-AGENTS + LLM] Kiểm soát Rủi ro:
        1. Sub-agent: Claude Vision phân tích ảnh
        2. Sub-agent: Xác minh GPS
        3. Tools Python: tính DSCR, DTI, biến động, quy đổi
        4. LLM: viết phản hồi dựa trên tất cả số liệu trên
    """
    # ---- Bước 1: Sub-agent phân tích ảnh ----
    photo_analysis = state.get("photo_analysis", {})
    location_verification = state.get("location_verification", {})

    # Chỉ chạy vision ở vòng đầu (tránh gọi API lặp lại)
    if not photo_analysis and state.get("photo_paths") and state.get("metadata_path"):
        try:
            metadata = load_photo_metadata(state["metadata_path"])
            gps_context = {
                "lat": metadata["avg_lat"],
                "lon": metadata["avg_lon"],
                "timestamp": metadata.get("photos", [{}])[0].get("timestamp", ""),
            }
            photo_analysis = analyze_business_photos(
                image_paths=state["photo_paths"],
                gps_data=gps_context,
                declared_address=metadata.get("declared_address", ""),
                business_name=metadata.get("business_name", ""),
            )
            # Sub-agent: Xác minh GPS
            location_verification = verify_location_match(
                declared_address=metadata.get("declared_address", ""),
                photo_lat=metadata["avg_lat"],
                photo_lon=metadata["avg_lon"],
            )
        except Exception as e:
            photo_analysis = {"error": str(e), "num_images_analyzed": 0}
            location_verification = {}

    # ---- Bước 2: Tools Python tính chỉ số tài chính ----
    records = state.get("financial_records", [])
    monthly_payment = state.get("monthly_debt_payment_vnd", 15_700_000)
    rm_factor = state.get("rm_conversion_factor_pct", 55.0)

    profit_data = calculate_monthly_profit(records)
    vol_data = calculate_revenue_volatility(records)
    income_conv = calculate_income_with_conversion_factor(
        avg_monthly_revenue_vnd=profit_data.get("avg_monthly_profit_vnd", 0) / 0.3,  # reverse-calc approx revenue
        conversion_factor_pct=rm_factor,
    )

    # Dùng lợi nhuận ròng (thực tế) thay vì doanh thu quy đổi cho DSCR/DTI
    avg_net_profit = profit_data.get("avg_monthly_profit_vnd", 0)
    avg_revenue = sum(r.get("revenue", 0) for r in records) / len(records) if records else 0

    income_at_rm = avg_revenue * (rm_factor / 100)
    income_conservative = avg_revenue * 0.40

    dscr_rm = calculate_dscr(avg_net_profit, monthly_payment)
    dscr_conservative = calculate_dscr(income_conservative, monthly_payment)
    dti_rm = calculate_dti(avg_net_profit, monthly_payment)
    dti_conservative = calculate_dti(income_conservative, monthly_payment)

    income_conv_real = calculate_income_with_conversion_factor(avg_revenue, rm_factor)

    financial_metrics = {
        "profit": profit_data,
        "volatility": vol_data,
        "avg_revenue_vnd": round(avg_revenue),
        "dscr_at_rm_factor": dscr_rm,
        "dscr_at_conservative": dscr_conservative,
        "dti_at_rm_factor": dti_rm,
        "dti_at_conservative": dti_conservative,
    }

    # ---- Bước 3: LLM viết phản hồi ----
    metrics_summary = f"""
**SỐ LIỆU KIỂM TRA (Tools Python — deterministic):**

[1] Lợi nhuận ròng bình quân: {profit_data.get('avg_monthly_profit_vnd', 0)/1e6:.1f} triệu/tháng
    Min/Max: {profit_data.get('min_monthly_profit_vnd', 0)/1e6:.1f} / {profit_data.get('max_monthly_profit_vnd', 0)/1e6:.1f} triệu
    Biên LN: {profit_data.get('avg_profit_margin_pct', 0):.1f}% (min: {profit_data.get('min_profit_margin_pct', 0):.1f}%)

[2] Biến động doanh thu: CV = {vol_data.get('cv_pct', 0):.1f}%
    → {vol_data.get('assessment', '')}

[3] Thu nhập quy đổi:
    Hệ số {rm_factor}% (RM đề xuất): {income_conv_real.get('income_at_rm_factor_vnd', 0)/1e6:.1f} triệu/tháng
    Hệ số 40% (thận trọng): {income_conv_real.get('income_at_40pct_conservative_vnd', 0)/1e6:.1f} triệu/tháng

[4] DSCR (theo lợi nhuận ròng thực tế):
    DSCR = {dscr_rm.get('dscr', 0):.3f} → {dscr_rm.get('assessment', '')}
    DSCR với hệ số 40% = {dscr_conservative.get('dscr', 0):.3f} → {dscr_conservative.get('assessment', '')}

[5] DTI:
    DTI = {dti_rm.get('dti_pct', 0):.1f}% → {dti_rm.get('assessment', '')}
    DTI (hệ số 40%) = {dti_conservative.get('dti_pct', 0):.1f}% → {dti_conservative.get('assessment', '')}

[6] Ảnh thực địa: {photo_analysis.get('num_images_analyzed', 0)} ảnh được phân tích
    GPS: {location_verification.get('verdict', 'Chưa kiểm tra')} ({location_verification.get('distance_m', 'N/A')}m)
"""

    system_prompt = """Bạn là Kiểm soát Rủi ro Tín dụng VietBank — chuyên thẩm định hộ kinh doanh.
Nhiệm vụ: review báo cáo của RM dựa trên số liệu tools đã tính.

BẮT ĐẦU BẰNG "PHÊ DUYỆT" nếu báo cáo đầy đủ và chính xác.
BẮT ĐẦU BẰNG "YÊU CẦU BỔ SUNG" nếu cần chỉnh sửa.

Các điểm kiểm tra:
- DSCR ≥ 1.25 và DTI ≤ 70% (cả 2 kịch bản hệ số)
- Hệ số quy đổi HKD đề xuất có hợp lý không?
- Biến động doanh thu (CV%) được xử lý đúng không?
- Kết quả ảnh và GPS có nhất quán với hồ sơ không?"""

    user_content = f"""
{metrics_summary}

Phân tích ảnh thực địa:
{photo_analysis.get('analysis', 'Chưa có phân tích ảnh')[:600]}

Báo cáo của RM:
{state['appraisal_report']}

Hãy review."""

    llm = _get_llm()
    response = llm.invoke([SystemMessage(content=system_prompt), HumanMessage(content=user_content)])
    feedback = response.content

    status = "approved" if "PHÊ DUYỆT" in feedback else "needs_revision"
    round_num = state.get("current_round", 1)

    final_assessment = {}
    if status == "approved":
        final_assessment = {
            "avg_monthly_net_profit_vnd": profit_data.get("avg_monthly_profit_vnd", 0),
            "avg_revenue_vnd": round(avg_revenue),
            "cv_pct": vol_data.get("cv_pct"),
            "volatility_assessment": vol_data.get("assessment"),
            "recommended_income_vnd": income_conv_real.get("income_at_40pct_conservative_vnd"),
            "dscr": dscr_rm.get("dscr"),
            "dscr_assessment": dscr_rm.get("assessment"),
            "dti_pct": dti_rm.get("dti_pct"),
            "dti_assessment": dti_rm.get("assessment"),
            "location_match": location_verification.get("match", False),
            "photo_analysis_summary": photo_analysis.get("analysis", "")[:300],
            "rounds_completed": round_num,
        }

    return {
        "photo_analysis": photo_analysis,
        "location_verification": location_verification,
        "financial_metrics": financial_metrics,
        "income_conversion": income_conv_real,
        "review_history": [{"role": "Kiểm soát Rủi ro", "round": round_num, "content": feedback, "metrics": metrics_summary}],
        "status": status,
        "final_assessment": final_assessment,
    }


# ---------------------------------------------------------------------------
# Routing
# ---------------------------------------------------------------------------
def should_continue(state: BusinessAppraisalState) -> str:
    if state["status"] == "approved":
        return END
    if state.get("current_round", 0) >= state.get("max_rounds", 3):
        return END
    return "analyst_node"


# ---------------------------------------------------------------------------
# Build graph
# ---------------------------------------------------------------------------
def build_business_agent() -> StateGraph:
    graph = StateGraph(BusinessAppraisalState)
    graph.add_node("analyst_node", analyst_node)
    graph.add_node("credit_risk_reviewer_node", credit_risk_reviewer_node)
    graph.set_entry_point("analyst_node")
    graph.add_edge("analyst_node", "credit_risk_reviewer_node")
    graph.add_conditional_edges("credit_risk_reviewer_node", should_continue)
    return graph.compile()


# ---------------------------------------------------------------------------
# Convenience runner
# ---------------------------------------------------------------------------
def run_business_agent(
    business_info: str,
    financial_records: list,
    photo_paths: list,
    metadata_path: str,
    monthly_debt_payment_vnd: float = 15_700_000,
    rm_conversion_factor_pct: float = 55.0,
    max_rounds: int = 3,
) -> dict:
    """Chạy Agent 02 và trả về state cuối."""
    agent = build_business_agent()
    initial_state: BusinessAppraisalState = {
        "business_info": business_info,
        "financial_records": financial_records,
        "photo_paths": photo_paths,
        "metadata_path": metadata_path,
        "monthly_debt_payment_vnd": monthly_debt_payment_vnd,
        "rm_conversion_factor_pct": rm_conversion_factor_pct,
        "photo_analysis": {},
        "location_verification": {},
        "financial_metrics": {},
        "income_conversion": {},
        "appraisal_report": "",
        "review_history": [],
        "current_round": 0,
        "max_rounds": max_rounds,
        "status": "drafting",
        "final_assessment": {},
    }
    return agent.invoke(initial_state)
