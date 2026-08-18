"""
Agent 01 — BẤT ĐỘNG SẢN: Công cụ Python (deterministic, không gọi LLM)
────────────────────────────────────────────────────────────────────────
Nguyên tắc: Tools chỉ tính số và tra cứu dữ liệu.
            LLM chỉ dùng để suy luận và viết báo cáo.
"""

import json
import math
from typing import Optional

# ---------------------------------------------------------------------------
# 1. Dữ liệu giá thị trường (mock — trong thực tế: gọi API bất động sản)
# ---------------------------------------------------------------------------

# Bảng giá tham chiếu theo dự án (triệu VNĐ/m²), tháng 09/2025
_MARKET_PRICE_DB = {
    "ocean park 1": {"min": 50, "max": 62, "avg": 55, "trend": "+8%/năm", "source": "BatDongSan.com.vn"},
    "ocean park": {"min": 50, "max": 62, "avg": 55, "trend": "+8%/năm", "source": "BatDongSan.com.vn"},
    "vinhomes ocean park": {"min": 50, "max": 62, "avg": 55, "trend": "+8%/năm", "source": "BatDongSan.com.vn"},
    "the sholi": {"min": 52, "max": 60, "avg": 56, "trend": "+7%/năm", "source": "CafeF.vn"},
    "the matrix one": {"min": 65, "max": 85, "avg": 72, "trend": "+10%/năm", "source": "VnExpress"},
    "vinhomes smart city": {"min": 45, "max": 58, "avg": 50, "trend": "+6%/năm", "source": "BatDongSan.com.vn"},
    "times city": {"min": 48, "max": 60, "avg": 53, "trend": "+5%/năm", "source": "Alonha.vn"},
    "default": {"min": 35, "max": 80, "avg": 50, "trend": "N/A", "source": "Ước tính"},
}

# Giá cho thuê tham chiếu (triệu VNĐ/tháng) theo diện tích + vị trí
_RENTAL_RATE_DB = {
    "cao cap": {"rate_per_sqm": 200000, "unit": "VNĐ/m²/tháng"},  # ~200k/m²/tháng
    "trung cap": {"rate_per_sqm": 150000, "unit": "VNĐ/m²/tháng"},
    "binh dan": {"rate_per_sqm": 100000, "unit": "VNĐ/m²/tháng"},
}


def search_bds_market_price(project_name: str, area_sqm: float) -> dict:
    """
    [TOOL — Python] Tra giá thị trường BĐS theo tên dự án.

    Trong môi trường thực tế: gọi API BatDongSan.com hoặc DuckDuckGo search.
    Trong demo: dùng bảng giá tham chiếu nội bộ + kết quả tìm kiếm mô phỏng.

    Args:
        project_name: Tên dự án (vd: "Ocean Park 1", "Vinhomes Smart City")
        area_sqm: Diện tích căn hộ (m²)

    Returns:
        dict: Thông tin giá thị trường, khoảng giá hợp lý
    """
    key = project_name.lower().strip()
    market = None
    for k, v in _MARKET_PRICE_DB.items():
        if k in key or key in k:
            market = v
            break
    if market is None:
        market = _MARKET_PRICE_DB["default"]

    price_min = market["min"] * area_sqm * 1_000_000
    price_max = market["max"] * area_sqm * 1_000_000
    price_avg = market["avg"] * area_sqm * 1_000_000

    return {
        "project": project_name,
        "area_sqm": area_sqm,
        "price_per_sqm_min_trieu": market["min"],
        "price_per_sqm_max_trieu": market["max"],
        "price_per_sqm_avg_trieu": market["avg"],
        "estimated_value_min_vnd": price_min,
        "estimated_value_max_vnd": price_max,
        "estimated_value_avg_vnd": price_avg,
        "price_trend": market["trend"],
        "source": market["source"],
        "note": f"Dải giá tham chiếu tháng 09/2025 cho {project_name}",
    }


def calculate_price_per_sqm(total_price_vnd: float, area_sqm: float) -> dict:
    """
    [TOOL — Python] Tính giá/m² từ tổng giá và diện tích.

    Args:
        total_price_vnd: Tổng giá trị tài sản (VNĐ)
        area_sqm: Diện tích (m²)

    Returns:
        dict: Giá/m² và đánh giá so với thị trường
    """
    if area_sqm <= 0:
        return {"error": "Diện tích không hợp lệ"}

    price_per_sqm = total_price_vnd / area_sqm
    price_per_sqm_trieu = price_per_sqm / 1_000_000

    return {
        "total_price_vnd": total_price_vnd,
        "area_sqm": area_sqm,
        "price_per_sqm_vnd": price_per_sqm,
        "price_per_sqm_trieu": round(price_per_sqm_trieu, 2),
    }


def calculate_ltv(property_value_vnd: float, loan_amount_vnd: float) -> dict:
    """
    [TOOL — Python] Tính tỷ lệ LTV (Loan-to-Value).

    Ngưỡng nội bộ VietBank:
        LTV ≤ 70%: Chấp thuận
        LTV 70–80%: Xem xét bổ sung TSBD
        LTV > 80%: Yêu cầu bổ sung tài sản bảo đảm

    Args:
        property_value_vnd: Giá trị tài sản thẩm định (VNĐ)
        loan_amount_vnd: Số tiền vay (VNĐ)

    Returns:
        dict: LTV%, đánh giá theo ngưỡng VietBank
    """
    if property_value_vnd <= 0:
        return {"error": "Giá trị tài sản không hợp lệ"}

    ltv_pct = (loan_amount_vnd / property_value_vnd) * 100

    if ltv_pct <= 70:
        assessment = "ĐẠT — Trong ngưỡng chấp thuận"
        risk = "Thấp"
    elif ltv_pct <= 80:
        assessment = "XEM XÉT — Cần thêm TSBD hoặc giảm số tiền vay"
        risk = "Trung bình"
    else:
        assessment = "KHÔNG ĐẠT — Vượt ngưỡng tối đa 80%"
        risk = "Cao"

    return {
        "property_value_vnd": property_value_vnd,
        "loan_amount_vnd": loan_amount_vnd,
        "ltv_pct": round(ltv_pct, 2),
        "threshold_vietbank": 70,
        "assessment": assessment,
        "risk_level": risk,
    }


def estimate_rental_yield(
    area_sqm: float,
    property_value_vnd: float,
    monthly_rental_vnd: float,
) -> dict:
    """
    [TOOL — Python] Tính rental yield (lợi suất cho thuê) và đánh giá tính hợp lý.

    Benchmarks:
        Yield > 5%/năm: Rất tốt
        Yield 3–5%/năm: Bình thường
        Yield < 3%/năm: Thấp (cần kiểm tra lại giá thuê)

    Args:
        area_sqm: Diện tích (m²)
        property_value_vnd: Giá trị tài sản (VNĐ)
        monthly_rental_vnd: Tiền thuê/tháng (VNĐ)

    Returns:
        dict: Yield%, đánh giá tính hợp lý của thu nhập cho thuê
    """
    annual_rental = monthly_rental_vnd * 12
    gross_yield_pct = (annual_rental / property_value_vnd) * 100
    # Net yield ≈ gross yield × 0.85 (trừ chi phí quản lý ~15%)
    net_yield_pct = gross_yield_pct * 0.85

    rate_per_sqm = monthly_rental_vnd / area_sqm

    if gross_yield_pct >= 5:
        yield_assessment = "TỐT — Lợi suất cao, thu nhập cho thuê hấp dẫn"
    elif gross_yield_pct >= 3:
        yield_assessment = "BÌNH THƯỜNG — Phổ biến tại khu vực đô thị lớn"
    else:
        yield_assessment = "THẤP — Cần xác minh lại giá thuê có phản ánh thị trường"

    return {
        "area_sqm": area_sqm,
        "monthly_rental_vnd": monthly_rental_vnd,
        "annual_rental_vnd": annual_rental,
        "property_value_vnd": property_value_vnd,
        "gross_yield_pct": round(gross_yield_pct, 2),
        "net_yield_pct": round(net_yield_pct, 2),
        "rental_rate_per_sqm": round(rate_per_sqm, 0),
        "assessment": yield_assessment,
    }


def compare_declared_vs_market(
    declared_value_vnd: float,
    market_min_vnd: float,
    market_max_vnd: float,
) -> dict:
    """
    [TOOL — Python] So sánh giá khai báo với dải giá thị trường.

    Args:
        declared_value_vnd: Giá trị khai báo (VNĐ)
        market_min_vnd: Giá thị trường thấp nhất (VNĐ)
        market_max_vnd: Giá thị trường cao nhất (VNĐ)

    Returns:
        dict: Đánh giá giá khai báo có hợp lý không
    """
    market_avg = (market_min_vnd + market_max_vnd) / 2
    deviation_pct = ((declared_value_vnd - market_avg) / market_avg) * 100

    if market_min_vnd <= declared_value_vnd <= market_max_vnd:
        verdict = "HỢP LÝ — Giá khai báo nằm trong biên thị trường"
    elif declared_value_vnd < market_min_vnd:
        verdict = f"THẤP HƠN THỊ TRƯỜNG — Thấp hơn {abs(deviation_pct):.1f}% so với trung bình"
    else:
        verdict = f"CAO HƠN THỊ TRƯỜNG — Cao hơn {deviation_pct:.1f}% so với trung bình (cần xem xét)"

    return {
        "declared_value_vnd": declared_value_vnd,
        "market_min_vnd": market_min_vnd,
        "market_max_vnd": market_max_vnd,
        "market_avg_vnd": market_avg,
        "deviation_pct": round(deviation_pct, 2),
        "verdict": verdict,
        "conservative_value_vnd": market_min_vnd,  # Giá trị thận trọng nhất
        "recommended_appraisal_vnd": market_avg,   # Giá trị khuyến nghị
    }
