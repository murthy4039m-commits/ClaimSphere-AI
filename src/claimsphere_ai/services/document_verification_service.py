
from sqlalchemy.orm import Session, joinedload

from claimsphere_ai.database.models import Policy
from claimsphere_ai.schemas.document_schema import (
    ExtractedClaimDocument,
)
from claimsphere_ai.schemas.investigation_schema import (
    DocumentFinding,
    DocumentVerificationAssessment,
)


def verify_policy_document(
    session: Session,
    document: ExtractedClaimDocument,
) -> DocumentVerificationAssessment:

    if not document.policy_number:
        return DocumentVerificationAssessment(
            assessment_status="incomplete",
            check_result="inconclusive",
            document_type=document.document_type,
            assessment_summary=(
                "Policy number is missing from the document. "
                "Database comparison cannot be performed."
            ),
            limitations=["Policy number is unavailable."],
        )

    policy = (
        session.query(Policy)
        .options(
            joinedload(Policy.customer),
            joinedload(Policy.vehicle),
        )
        .filter(
            Policy.policy_number == document.policy_number
        )
        .first()
    )

    if not policy:
        return DocumentVerificationAssessment(
            assessment_status="completed",
            check_result="flagged",
            document_type=document.document_type,
            extracted_fields={
                "policy_number": document.policy_number
            },
            findings=[
                DocumentFinding(
                    field_name="policy_number",
                    extracted_value=document.policy_number,
                    database_value=None,
                    finding_status="mismatch",
                    explanation=(
                        "The extracted policy number was not found "
                        "in the database."
                    ),
                )
            ],
            assessment_summary=(
                "The document references a policy number "
                "that was not found in the database."
            ),
        )

    comparisons = [
        (
            "policy_number",
            document.policy_number,
            policy.policy_number,
        ),
        (
            "customer_name",
            document.customer_name,
            policy.customer.full_name,
        ),
        (
            "vehicle_registration",
            document.vehicle_registration,
            policy.vehicle.registration_number,
        ),
        (
            "insurer_name",
            document.insurer_name,
            policy.insurer_name,
        ),
    ]

    findings = []

    for field_name, extracted_value, database_value in comparisons:

        if not extracted_value or not database_value:
            status = "unverifiable"
            explanation = "Required information is unavailable."

        elif extracted_value.strip().casefold() == str(
            database_value
        ).strip().casefold():
            status = "match"
            explanation = "Document value matches database value."

        else:
            status = "mismatch"
            explanation = "Document value differs from database value."

        findings.append(
            DocumentFinding(
                field_name=field_name,
                extracted_value=extracted_value,
                database_value=str(database_value),
                finding_status=status,
                explanation=explanation,
            )
        )

    has_mismatch = any(
        item.finding_status == "mismatch"
        for item in findings
    )

    has_unverifiable = any(
        item.finding_status == "unverifiable"
        for item in findings
    )

    if has_mismatch:
        check_result = "flagged"
        assessment_status = "completed"
        summary = (
            "One or more policy document fields differ "
            "from the database. Human review is required."
        )

    elif has_unverifiable:
        check_result = "inconclusive"
        assessment_status = "incomplete"
        summary = (
            "Some document fields could not be verified."
        )

    else:
        check_result = "clear"
        assessment_status = "completed"
        summary = (
            "All compared policy document fields match "
            "the database records."
        )

    limitations = [
        "Matching fields do not prove that a document is genuine.",
        "Digital signatures and document tampering are not verified.",
    ]

    return DocumentVerificationAssessment(
        assessment_status=assessment_status,
        check_result=check_result,
        document_type=document.document_type,
        extracted_fields={
            key: value
            for key, value in {
                "policy_number": document.policy_number,
                "customer_name": document.customer_name,
                "vehicle_registration": document.vehicle_registration,
                "insurer_name": document.insurer_name,
            }.items()
            if value is not None
        },
        findings=findings,
        assessment_summary=summary,
        limitations=limitations,
    )
