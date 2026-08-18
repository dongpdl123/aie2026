"""
Agent 03 — Supervisor: FastAPI Service
───────────────────────────────────────
Chạy: uvicorn services.agent03_supervisor.app:app --port 8003 --reload

Agent 03 là điểm vào duy nhất từ bên ngoài.
Nó sẽ gọi Agent 01 và Agent 02 (HTTP hoặc in-process).
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", ".env"))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from services.agent03_supervisor.agent import run_supervisor_agent

app = FastAPI(
    title="Agent 03 — Supervisor Thẩm định Tín dụng",
    description="VietBank Multi-Agent Credit System — Orchestrator Agent",
    version="1.0.0",
)


class SupervisorRequest(BaseModel):
    credit_application: str
    financial_records: list
    photo_paths: list
    metadata_path: str
    max_rounds: int = 2


class SupervisorResponse(BaseModel):
    status: str
    final_decision: str
    risk_level: str
    synthesis_report: str
    review_history: list
    real_estate_result: dict
    business_result: dict
    combined_income_vnd: float
    combined_dscr: float
    combined_dti_pct: float


@app.get("/health")
def health():
    return {"status": "ok", "agent": "agent03_supervisor"}


@app.post("/appraise", response_model=SupervisorResponse)
def appraise(req: SupervisorRequest):
    """
    Thẩm định tín dụng tổng hợp — orchestrates Agent 01 và Agent 02.
    """
    try:
        result = run_supervisor_agent(
            credit_application=req.credit_application,
            financial_records=req.financial_records,
            photo_paths=req.photo_paths,
            metadata_path=req.metadata_path,
            max_rounds=req.max_rounds,
        )
        return SupervisorResponse(
            status=result["status"],
            final_decision=result.get("final_decision", ""),
            risk_level=result.get("risk_level", ""),
            synthesis_report=result["synthesis_report"],
            review_history=result.get("review_history", []),
            real_estate_result=result.get("real_estate_result", {}),
            business_result=result.get("business_result", {}),
            combined_income_vnd=result.get("combined_income_vnd", 0),
            combined_dscr=result.get("combined_dscr", 0),
            combined_dti_pct=result.get("combined_dti_pct", 0),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
