"""
Agent 02 — HỘ KINH DOANH: Công cụ Python (deterministic)
──────────────────────────────────────────────────────────
Các hàm tính toán tài chính — kết quả xác định, không phụ thuộc LLM.
"""

import math
import statistics
from typing import Any


# ---------------------------------------------------------------------------
# 1. Phân tích dòng tiền từ sao kê JSON
# ---------------------------------------------------------------------------

def calculate_monthly_profit(records: list[dict]) -> dict:
    """
    [TOOL — Python] Tính lợi nhuận ròng hàng tháng từ sao kê HKD.

    Args:
        records: List[dict] với keys: month, revenue, cogs, operating_expense

    Returns:
        dict: avg/min/max lợi nhuận, biên lợi nhuận
    """
    if not records:
        return {"error": "Không có dữ liệu sao kê"}

    profits = []
    margins = []
    revenues = []

    for r in records:
        rev = r.get("revenue", 0)
        cogs = r.get("cogs", 0)
        opex = r.get("operating_expense", 0)
        profit = rev - cogs - opex
        profits.append(profit)
        revenues.append(rev)
        margins.append((profit / rev * 100) if rev > 0 else 0)

    avg_profit = statistics.mean(profits)
    min_profit = min(profits)
    max_profit = max(profits)
    avg_margin = statistics.mean(margins)
    min_margin = min(margins)

    return {
        "num_months": len(records),
        "avg_monthly_profit_vnd": round(avg_profit),
        "min_monthly_profit_vnd": round(min_profit),
        "max_monthly_profit_vnd": round(max_profit),
        "avg_profit_margin_pct": round(avg_margin, 2),
        "min_profit_margin_pct": round(min_margin, 2),
        "total_profit_vnd": round(sum(profits)),
        "months_with_positive_profit": sum(1 for p in profits if p > 0),
    }


def calculate_revenue_volatility(records: list[dict]) -> dict:
    """
    [TOOL — Python] Đo độ biến động doanh thu (Coefficient of Variation).

    CV% = std_dev / mean × 100
    Ngưỡng đánh giá:
        CV ≤ 20%: Ổn định
        CV 20–40%: Biến động trung bình (chấp nhận được)
        CV > 40%: Biến động cao (cần thẩm định thêm)

    Args:
        records: List[dict] với key: revenue

    Returns:
        dict: CV%, đánh giá mức độ ổn định
    """
    if not records:
        return {"error": "Không có dữ liệu"}

    revenues = [r.get("revenue", 0) for r in records]
    mean_rev = statistics.mean(revenues)
    std_dev = statistics.stdev(revenues) if len(revenues) > 1 else 0
    cv_pct = (std_dev / mean_rev * 100) if mean_rev > 0 else 0

    if cv_pct <= 20:
        assessment = "ỔN ĐỊNH — Doanh thu đều, rủi ro thấp"
    elif cv_pct <= 40:
        assessment = "BIẾN ĐỘNG TRUNG BÌNH — Có mùa vụ, nhưng chấp nhận được"
    else:
        assessment = "BIẾN ĐỘNG CAO — Cần phân tích thêm nguồn gốc biến động"

    return {
        "mean_revenue_vnd": round(mean_rev),
        "std_dev_vnd": round(std_dev),
        "cv_pct": round(cv_pct, 2),
        "min_revenue_vnd": min(revenues),
        "max_revenue_vnd": max(revenues),
        "revenue_range_ratio": round(max(revenues) / min(revenues), 2),
        "assessment": assessment,
    }


def calculate_dscr(monthly_income_vnd: float, monthly_debt_payment_vnd: float) -> dict:
    """
    [TOOL — Python] Hệ số trả nợ DSCR (Debt Service Coverage Ratio).

    DSCR = Thu nhập ròng / Nghĩa vụ trả nợ tháng
    Ngưỡng VietBank: DSCR ≥ 1.25 → ĐẠT

    Args:
        monthly_income_vnd: Thu nhập ròng/tháng (VNĐ)
        monthly_debt_payment_vnd: Trả nợ/tháng (VNĐ)

    Returns:
        dict: DSCR và đánh giá
    """
    if monthly_debt_payment_vnd <= 0:
        return {"error": "Nghĩa vụ trả nợ phải > 0"}

    dscr = monthly_income_vnd / monthly_debt_payment_vnd

    if dscr >= 1.25:
        assessment = "ĐẠT — DSCR đủ khả năng trả nợ"
        risk = "Thấp"
    elif dscr >= 1.0:
        assessment = "THEO DÕI — DSCR tối thiểu, không có biên an toàn"
        risk = "Trung bình"
    else:
        assessment = "KHÔNG ĐẠT — DSCR dưới 1.0, không đủ khả năng trả nợ"
        risk = "Cao"

    return {
        "monthly_income_vnd": monthly_income_vnd,
        "monthly_payment_vnd": monthly_debt_payment_vnd,
        "dscr": round(dscr, 3),
        "threshold": 1.25,
        "assessment": assessment,
        "risk_level": risk,
    }


def calculate_dti(
    total_monthly_income_vnd: float,
    total_monthly_debt_payment_vnd: float
) -> dict:
    """
    [TOOL — Python] Tỷ lệ nợ/thu nhập DTI (Debt-to-Income Ratio).

    DTI = Tổng trả nợ / Tổng thu nhập × 100%
    Ngưỡng VietBank: DTI ≤ 70% → ĐẠT

    Args:
        total_monthly_income_vnd: Tổng thu nhập tháng (tất cả nguồn)
        total_monthly_debt_payment_vnd: Tổng trả nợ tháng (tất cả khoản nợ)

    Returns:
        dict: DTI% và đánh giá
    """
    if total_monthly_income_vnd <= 0:
        return {"error": "Thu nhập phải > 0"}

    dti_pct = (total_monthly_debt_payment_vnd / total_monthly_income_vnd) * 100

    if dti_pct <= 50:
        assessment = "TỐT — DTI thoải mái, nhiều dư địa tài chính"
        risk = "Thấp"
    elif dti_pct <= 70:
        assessment = "ĐẠT — DTI trong ngưỡng chấp thuận (≤ 70%)"
        risk = "Trung bình"
    else:
        assessment = "KHÔNG ĐẠT — DTI vượt ngưỡng 70%"
        risk = "Cao"

    return {
        "total_income_vnd": total_monthly_income_vnd,
        "total_payment_vnd": total_monthly_debt_payment_vnd,
        "dti_pct": round(dti_pct, 2),
        "threshold_pct": 70,
        "assessment": assessment,
        "risk_level": risk,
    }


def calculate_income_with_conversion_factor(
    avg_monthly_revenue_vnd: float,
    conversion_factor_pct: float,
) -> dict:
    """
    [TOOL — Python] Quy đổi doanh thu HKD sang thu nhập tính toán theo hệ số quy đổi.

    Ngân hàng không dùng 100% doanh thu HKD làm thu nhập vì:
        - Chưa trừ chi phí
        - Rủi ro ổn định
    VietBank: hệ số quy đổi thường 40–60%

    Args:
        avg_monthly_revenue_vnd: Doanh thu bình quân tháng
        conversion_factor_pct: Hệ số quy đổi (vd: 55.0 = 55%)

    Returns:
        dict: Thu nhập quy đổi ở các mức hệ số
    """
    income_at_factor = avg_monthly_revenue_vnd * (conversion_factor_pct / 100)

    # Stress test: tính thêm ở mức thận trọng 40%
    income_conservative = avg_monthly_revenue_vnd * 0.40
    income_moderate = avg_monthly_revenue_vnd * 0.50

    return {
        "avg_monthly_revenue_vnd": avg_monthly_revenue_vnd,
        "rm_proposed_factor_pct": conversion_factor_pct,
        "income_at_rm_factor_vnd": round(income_at_factor),
        "income_at_40pct_conservative_vnd": round(income_conservative),
        "income_at_50pct_moderate_vnd": round(income_moderate),
        "note": "VietBank thường dùng 40–60% tùy mức độ ổn định doanh thu",
    }


def verify_location_match(
    declared_address: str,
    photo_lat: float,
    photo_lon: float,
    expected_lat: float = 20.9847,
    expected_lon: float = 105.7834,
) -> dict:
    """
    [TOOL — Python] Xác minh GPS ảnh có khớp với địa chỉ khai báo.

    Tính khoảng cách Haversine giữa 2 tọa độ.

    Args:
        declared_address: Địa chỉ khai báo
        photo_lat, photo_lon: Tọa độ GPS trung bình của các ảnh
        expected_lat, expected_lon: Tọa độ kỳ vọng từ geocoding địa chỉ

    Returns:
        dict: Khoảng cách (m) và kết quả xác minh
    """
    R = 6371000  # Bán kính Trái Đất (m)
    phi1, phi2 = math.radians(photo_lat), math.radians(expected_lat)
    dphi = math.radians(expected_lat - photo_lat)
    dlambda = math.radians(expected_lon - photo_lon)

    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    distance_m = 2 * R * math.asin(math.sqrt(a))

    if distance_m <= 50:
        verdict = "KHỚP — GPS ảnh xác nhận đúng địa điểm kinh doanh"
        match = True
    elif distance_m <= 200:
        verdict = "GẦN KHỚP — Sai lệch nhỏ, có thể do GPS drift trong nhà"
        match = True
    else:
        verdict = f"KHÔNG KHỚP — Cách địa chỉ khai báo {distance_m:.0f}m, cần xác minh"
        match = False

    return {
        "declared_address": declared_address,
        "photo_gps": {"lat": photo_lat, "lon": photo_lon},
        "expected_gps": {"lat": expected_lat, "lon": expected_lon},
        "distance_m": round(distance_m, 1),
        "match": match,
        "verdict": verdict,
    }
