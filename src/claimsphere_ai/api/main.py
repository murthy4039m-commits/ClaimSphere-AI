from fastapi import FastAPI, HTTPException, UploadFile, File, Form, BackgroundTasks
from fastapi.responses import FileResponse
from uuid import uuid4
import logging
from claimsphere_ai.schemas.claim_schema import ClaimSubmission
from claimsphere_ai.graph.policy_graph import policy_graph
from claimsphere_ai.reports.final_report_generator import (
    generate_final_report,
)

import json
from pydantic import ValidationError
from tempfile import TemporaryDirectory
from pathlib import Path
from starlette.concurrency import run_in_threadpool

logger = logging.getLogger(__name__)
investigation_jobs = {}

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
        logger.exception("Claim investigation failed")
        raise HTTPException(
            status_code=500,
            detail="Claim investigation failed due to an internal server error.",
        ) from exc


@app.post("/claims/investigate-with-repair-bill")
async def investigate_claim_with_repair_bill(
    claim_data: str = Form(...),
    repair_bill: UploadFile = File(...),
):
    try:
        submission = ClaimSubmission.model_validate_json(claim_data)
    except (json.JSONDecodeError, ValidationError) as exc:
        raise HTTPException(
            status_code=422,
            detail="Invalid claim data.",
        ) from exc

    if not repair_bill.filename or Path(repair_bill.filename).suffix.lower() != ".pdf":
        raise HTTPException(status_code=400, detail="Upload a PDF repair bill.")

    try:
        content = await repair_bill.read()

        if not content.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is not a valid PDF.",
            )

        with TemporaryDirectory() as temp_dir:
            bill_path = Path(temp_dir) / "repair_bill.pdf"
            bill_path.write_bytes(content)

            final_state = await run_in_threadpool(
                policy_graph.invoke,
                {
                    "claim_submission": submission,
                    "repair_bill_path": str(bill_path),
                },
            )

            report_path = await run_in_threadpool(
                generate_final_report,
                final_state,
            )

        return FileResponse(
            path=report_path,
            media_type="application/pdf",
            filename="claimsphere_investigation_report.pdf",
        )

    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Claim investigation with repair bill failed")
        raise HTTPException(
            status_code=500,
            detail="Claim investigation failed due to an internal server error.",
        ) from exc
    finally:
        await repair_bill.close()


@app.get("/claims/investigation-status/{job_id}")
def get_investigation_status(job_id: str):
    job = investigation_jobs.get(job_id)

    if not job:
        raise HTTPException(status_code=404, detail="Investigation job not found.")

    return {"job_id": job_id, "status": job["status"]}

@app.post("/claims/investigate-with-evidence")
async def investigate_claim_with_evidence(
    background_tasks: BackgroundTasks,
    claim_data: str = Form(...),
    vehicle_photos: list[UploadFile] = File(default=[]),
    accident_documents: list[UploadFile] = File(default=[]),
    repair_bill: UploadFile | None = File(default=None),
):
    try:
        submission = ClaimSubmission.model_validate_json(claim_data)
    except (json.JSONDecodeError, ValidationError) as exc:
        raise HTTPException(
            status_code=422,
            detail="Invalid claim data.",
        ) from exc

    if len(vehicle_photos) > 5 or len(accident_documents) > 5:
        raise HTTPException(
            status_code=400,
            detail="Maximum 5 vehicle photos and 5 accident documents allowed.",
        )

    uploads = vehicle_photos + accident_documents
    if repair_bill:
        uploads.append(repair_bill)

    max_file_size = 50 * 1024 * 1024
    max_total_size = 550 * 1024 * 1024
    total_size = 0

    temp_dir = TemporaryDirectory()

    try:
        temp_path = Path(temp_dir.name)
        image_paths = []
        accident_evidence_paths = []
        repair_bill_path = None

        for index, photo in enumerate(vehicle_photos):
            content = await photo.read(max_file_size + 1)
            total_size += len(content)

            if len(content) > max_file_size:
                raise HTTPException(
                    status_code=400,
                    detail="Each file must be 50 MB or smaller.",
                )

            suffix = Path(photo.filename or "").suffix.lower()
            if suffix not in {".jpg", ".jpeg", ".png"}:
                raise HTTPException(
                    status_code=400,
                    detail="Vehicle photos must be JPG, JPEG, or PNG.",
                )

            valid_image = (
                (suffix in {".jpg", ".jpeg"} and content.startswith(b"\xff\xd8\xff"))
                or (suffix == ".png" and content.startswith(b"\x89PNG\r\n\x1a\n"))
            )

            if not valid_image:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid vehicle image file.",
                )

            image_path = temp_path / f"vehicle_{index}{suffix}"
            image_path.write_bytes(content)
            image_paths.append(str(image_path))

        for index, document in enumerate(accident_documents):
            content = await document.read(max_file_size + 1)
            total_size += len(content)

            if len(content) > max_file_size:
                raise HTTPException(
                    status_code=400,
                    detail="Each file must be 50 MB or smaller.",
                )

            if (
                Path(document.filename or "").suffix.lower() != ".pdf"
                or not content.startswith(b"%PDF-")
            ):
                raise HTTPException(
                    status_code=400,
                    detail="Invalid accident evidence PDF.",
                )

            document_path = temp_path / f"accident_evidence_{index}.pdf"
            document_path.write_bytes(content)
            accident_evidence_paths.append(str(document_path))

        if repair_bill:
            content = await repair_bill.read(max_file_size + 1)
            total_size += len(content)

            if len(content) > max_file_size:
                raise HTTPException(
                    status_code=400,
                    detail="Repair bill must be 50 MB or smaller.",
                )

            if (
                Path(repair_bill.filename or "").suffix.lower() != ".pdf"
                or not content.startswith(b"%PDF-")
            ):
                raise HTTPException(
                    status_code=400,
                    detail="Invalid repair bill PDF.",
                )

            bill_path = temp_path / "repair_bill.pdf"
            bill_path.write_bytes(content)
            repair_bill_path = str(bill_path)

        if total_size > max_total_size:
            raise HTTPException(
                status_code=400,
                detail="Total upload size must not exceed 550 MB.",
            )

        job_id = str(uuid4())

        investigation_jobs[job_id] = {
            "status": "processing",
            "report_path": None,
        }

        background_tasks.add_task(
            run_investigation_job,
            job_id,
            submission,
            image_paths,
            accident_evidence_paths,
            repair_bill_path,
            temp_dir,
        )

        return {
            "job_id": job_id,
            "status": "processing",
            "message": "Investigation submitted successfully.",
        }

    except HTTPException:
        temp_dir.cleanup()
        raise

    except Exception as exc:
        temp_dir.cleanup()
        logger.exception("Claim investigation submission failed")
        raise HTTPException(
            status_code=500,
            detail="Claim investigation submission failed.",
        ) from exc

    finally:
        for upload in uploads:
            await upload.close()

def run_investigation_job(job_id, submission, image_paths, accident_evidence_paths, repair_bill_path, temp_dir):
    try:
        final_state = policy_graph.invoke({
            "claim_submission": submission,
            "image_paths": image_paths,
            "accident_evidence_paths": accident_evidence_paths,
            "repair_bill_path": repair_bill_path,
        })

        report_path = generate_final_report(final_state)

        investigation_jobs[job_id] = {
            "status": "completed",
            "report_path": str(report_path),
        }

    except Exception:
        logger.exception("Background investigation failed")
        investigation_jobs[job_id] = {
            "status": "failed",
            "report_path": None,
        }
    finally:
        temp_dir.cleanup()

@app.get("/claims/investigation-report/{job_id}")
def download_investigation_report(job_id: str):
    job = investigation_jobs.get(job_id)

    if not job:
        raise HTTPException(status_code=404, detail="Investigation job not found.")

    if job["status"] != "completed":
        raise HTTPException(status_code=409, detail="Investigation is not completed yet.")

    report_path = job.get("report_path")

    if not report_path or not Path(report_path).is_file():
        raise HTTPException(status_code=404, detail="Investigation report not found.")

    return FileResponse(
        path=report_path,
        media_type="application/pdf",
        filename="claimsphere_investigation_report.pdf",
    )