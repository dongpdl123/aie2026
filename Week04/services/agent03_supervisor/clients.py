"""
Agent 03 — Supervisor: HTTP Clients gọi Agent 01 và Agent 02
─────────────────────────────────────────────────────────────
ĐIỂM HỌC QUAN TRỌNG — Distributed Agents:
    Agent 03 gọi Agent 01 và Agent 02 qua HTTP.
    Ba agent có thể chạy trên 3 máy tính khác nhau.
    Agent 03 chỉ cần biết URL của Agent 01 và Agent 02.

Trong demo notebook: gọi trực tiếp (in-process) để không cần server
Trong môi trường thực: thay _call_*_inprocess bằng httpx.post(...)
"""

import json
import os
import sys
from typing import Optional

# ---- Cấu hình URL của các services (đổi khi deploy) ----
AGENT01_URL = os.getenv("AGENT01_URL", "http://localhost:8001")
AGENT02_URL = os.getenv("AGENT02_URL", "http://localhost:8002")


# ---------------------------------------------------------------------------
# Mode 1: Gọi qua HTTP (khi các service đang chạy riêng)
# ---------------------------------------------------------------------------
def call_real_estate_agent_http(
    property_info: str,
    loan_amount_vnd: float,
    max_rounds: int = 2,
) -> dict:
    """
    Gọi Agent 01 qua HTTP POST.

    ĐIỂM HỌC: Đây là HTTP call thực sự.
    Agent 03 không biết Agent 01 đang chạy ở đâu — chỉ cần URL.
    Agent 01 có thể ở máy khác, container khác, thậm chí cloud khác.
    """
    import httpx
    payload = {
        "property_info": property_info,
        "loan_amount_vnd": loan_amount_vnd,
        "max_rounds": max_rounds,
    }
    response = httpx.post(f"{AGENT01_URL}/analyze", json=payload, timeout=240.0)
    response.raise_for_status()
    return response.json()


def call_business_agent_http(
    business_info: str,
    financial_records: list,
    photo_paths: list,
    metadata_path: str,
    monthly_debt_payment_vnd: float = 15_700_000,
    rm_conversion_factor_pct: float = 55.0,
    max_rounds: int = 2,
) -> dict:
    """
    Gọi Agent 02 qua HTTP POST.

    ĐIỂM HỌC: Tương tự — Agent 03 delegate hoàn toàn sang Agent 02.
    """
    import httpx
    payload = {
        "business_info": business_info,
        "financial_records": financial_records,
        "photo_paths": photo_paths,
        "metadata_path": metadata_path,
        "monthly_debt_payment_vnd": monthly_debt_payment_vnd,
        "rm_conversion_factor_pct": rm_conversion_factor_pct,
        "max_rounds": max_rounds,
    }
    response = httpx.post(f"{AGENT02_URL}/analyze", json=payload, timeout=300.0)
    response.raise_for_status()
    return response.json()


# ---------------------------------------------------------------------------
# Mode 2: Gọi in-process (dùng trong notebook, không cần server)
# ---------------------------------------------------------------------------
def call_real_estate_agent_inprocess(
    property_info: str,
    loan_amount_vnd: float,
    max_rounds: int = 2,
) -> dict:
    """
    Gọi Agent 01 trực tiếp trong Python (cho demo notebook).

    Kết quả giống hệt HTTP mode — chỉ khác là không qua mạng.
    """
    # Import ở đây để tránh circular import
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if root not in sys.path:
        sys.path.insert(0, root)

    from services.agent01_bds.agent import run_real_estate_agent
    result = run_real_estate_agent(
        property_info=property_info,
        loan_amount_vnd=loan_amount_vnd,
        max_rounds=max_rounds,
    )
    return {
        "status": result["status"],
        "valuation_report": result["valuation_report"],
        "final_assessment": result.get("final_assessment", {}),
        "review_history": result.get("review_history", []),
        "rounds_completed": result.get("current_round", 0),
    }


def call_business_agent_inprocess(
    business_info: str,
    financial_records: list,
    photo_paths: list,
    metadata_path: str,
    monthly_debt_payment_vnd: float = 15_700_000,
    rm_conversion_factor_pct: float = 55.0,
    max_rounds: int = 2,
) -> dict:
    """
    Gọi Agent 02 trực tiếp trong Python (cho demo notebook).
    """
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if root not in sys.path:
        sys.path.insert(0, root)

    from services.agent02_hkd.agent import run_business_agent
    result = run_business_agent(
        business_info=business_info,
        financial_records=financial_records,
        photo_paths=photo_paths,
        metadata_path=metadata_path,
        monthly_debt_payment_vnd=monthly_debt_payment_vnd,
        rm_conversion_factor_pct=rm_conversion_factor_pct,
        max_rounds=max_rounds,
    )
    return {
        "status": result["status"],
        "appraisal_report": result["appraisal_report"],
        "final_assessment": result.get("final_assessment", {}),
        "review_history": result.get("review_history", []),
        "rounds_completed": result.get("current_round", 0),
    }


# ---------------------------------------------------------------------------
# Dispatcher: tự chọn mode dựa trên biến môi trường
# ---------------------------------------------------------------------------
USE_HTTP_MODE = os.getenv("USE_HTTP_MODE", "false").lower() == "true"


def call_real_estate_agent(property_info: str, loan_amount_vnd: float, max_rounds: int = 2) -> dict:
    """
    Smart dispatcher: dùng HTTP nếu USE_HTTP_MODE=true, ngược lại dùng in-process.
    """
    if USE_HTTP_MODE:
        return call_real_estate_agent_http(property_info, loan_amount_vnd, max_rounds)
    return call_real_estate_agent_inprocess(property_info, loan_amount_vnd, max_rounds)


def call_business_agent(
    business_info: str,
    financial_records: list,
    photo_paths: list,
    metadata_path: str,
    monthly_debt_payment_vnd: float = 15_700_000,
    rm_conversion_factor_pct: float = 55.0,
    max_rounds: int = 2,
) -> dict:
    """
    Smart dispatcher: dùng HTTP nếu USE_HTTP_MODE=true, ngược lại dùng in-process.
    """
    if USE_HTTP_MODE:
        return call_business_agent_http(
            business_info, financial_records, photo_paths, metadata_path,
            monthly_debt_payment_vnd, rm_conversion_factor_pct, max_rounds,
        )
    return call_business_agent_inprocess(
        business_info, financial_records, photo_paths, metadata_path,
        monthly_debt_payment_vnd, rm_conversion_factor_pct, max_rounds,
    )
