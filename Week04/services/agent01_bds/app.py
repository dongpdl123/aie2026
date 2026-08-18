"""
Agent 01 — BĐS: FastAPI Service
────────────────────────────────
Chạy: uvicorn services.agent01_bds.app:app --port 8001 --reload

Điểm học quan trọng:
    Agent 03 gọi Agent 01 qua HTTP POST /analyze
    → Hai agent có thể chạy trên 2 máy tính hoàn toàn khác nhau
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", ".env"))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from services.agent01_bds.agent import run_real_estate_agent

app = FastAPI(
    title="Agent 01 — Thẩm định Bất động sản",
    description="VietBank Multi-Agent Credit System — Specialized Real Estate Appraisal Agent",
    version="1.0.0",
)


class RealEstateRequest(BaseModel):
    property_info: str
    loan_amount_vnd: float
    max_rounds: int = 2


class RealEstateResponse(BaseModel):
    status: str
    valuation_report: str
    final_assessment: dict
    review_history: list
    rounds_completed: int


@app.get("/health")
def health():
    return {"status": "ok", "agent": "agent01_bds"}


@app.post("/analyze", response_model=RealEstateResponse)
def analyze_real_estate(req: RealEstateRequest):
    """
    Phân tích và định giá BĐS.

    Input: Thông tin BĐS dạng text + số tiền vay
    Output: Báo cáo định giá + đánh giá rủi ro
    """
    try:
        result = run_real_estate_agent(
            property_info=req.property_info,
            loan_amount_vnd=req.loan_amount_vnd,
            max_rounds=req.max_rounds,
        )
        return RealEstateResponse(
            status=result["status"],
            valuation_report=result["valuation_report"],
            final_assessment=result.get("final_assessment", {}),
            review_history=result.get("review_history", []),
            rounds_completed=result.get("current_round", 0),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
