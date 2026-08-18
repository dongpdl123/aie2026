"""
Agent 02 — HKD: FastAPI Service
────────────────────────────────
Chạy: uvicorn services.agent02_hkd.app:app --port 8002 --reload
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", ".env"))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from services.agent02_hkd.agent import run_business_agent

app = FastAPI(
    title="Agent 02 — Thẩm định Hộ kinh doanh",
    description="VietBank Multi-Agent Credit System — Business Appraisal Agent với Vision",
    version="1.0.0",
)


class BusinessRequest(BaseModel):
    business_info: str
    financial_records: list
    photo_paths: list
    metadata_path: str
    monthly_debt_payment_vnd: float = 15_700_000
    rm_conversion_factor_pct: float = 55.0
    max_rounds: int = 2


class BusinessResponse(BaseModel):
    status: str
    appraisal_report: str
    final_assessment: dict
    review_history: list
    rounds_completed: int


@app.get("/health")
def health():
    return {"status": "ok", "agent": "agent02_hkd"}


@app.post("/analyze", response_model=BusinessResponse)
def analyze_business(req: BusinessRequest):
    """Thẩm định hộ kinh doanh với phân tích ảnh và sao kê tài chính."""
    try:
        result = run_business_agent(
            business_info=req.business_info,
            financial_records=req.financial_records,
            photo_paths=req.photo_paths,
            metadata_path=req.metadata_path,
            monthly_debt_payment_vnd=req.monthly_debt_payment_vnd,
            rm_conversion_factor_pct=req.rm_conversion_factor_pct,
            max_rounds=req.max_rounds,
        )
        return BusinessResponse(
            status=result["status"],
            appraisal_report=result["appraisal_report"],
            final_assessment=result.get("final_assessment", {}),
            review_history=result.get("review_history", []),
            rounds_completed=result.get("current_round", 0),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
