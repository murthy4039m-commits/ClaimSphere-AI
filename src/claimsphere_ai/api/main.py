from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
import logging
from claimsphere_ai.schemas.claim_schema import ClaimSubmission
from claimsphere_ai.graph.policy_graph import policy_graph
from claimsphere_ai.reports.final_report_generator import (
    generate_final_report,
)
from tempfile import TemporaryDirectory
from pathlib import Path
import json
from pydantic import ValidationError
from tempfile import TemporaryDirectory
from pathlib import Path
from starlette.concurrency import run_in_threadpool

logger = logging.getLogger(__name__)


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


@app.post("/claims/investigate-with-evidence")
async def investigate_claim_with_evidence(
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

    try:
        with TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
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

            final_state = await run_in_threadpool(
                policy_graph.invoke,
                {
                    "claim_submission": submission,
                    "image_paths": image_paths,
                    "accident_evidence_paths": accident_evidence_paths,
                    "repair_bill_path": repair_bill_path,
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
        logger.exception("Claim investigation with evidence failed")
        raise HTTPException(
            status_code=500,
            detail="Claim investigation failed due to an internal server error.",
        ) from exc
    finally:
        for upload in uploads:
            await upload.close()
