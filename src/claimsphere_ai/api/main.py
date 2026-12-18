
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from claimsphere_ai.schemas.claim_schema import ClaimSubmission
from claimsphere_ai.graph.policy_graph import policy_graph
from claimsphere_ai.reports.final_report_generator import (
    generate_final_report,
)

app = FastAPI(
    title="ClaimSphere AI",
    description="Agentic AI platform for motor insurance claims investigation and fraud detection.",
    version="1.0.0",
)


@app.get("/")
def root():
    return {
        "message": "Welcome to ClaimSphere AI",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
    }


@app.post("/claims/investigate")
def investigate_claim(submission: ClaimSubmission):
    """Run claim investigation and return the generated PDF report."""

    try:
        final_state = policy_graph.invoke(
            {"claim_submission": submission}
        )

        report_path = generate_final_report(final_state)

        return FileResponse(
            path=report_path,
            media_type="application/pdf",
            filename="claimsphere_investigation_report.pdf",
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Claim investigation failed: {str(exc)}",
        ) from exc
