
from datetime import date
from typing import NotRequired, TypedDict
from langgraph.graph import StateGraph, START, END

from claimsphere_ai.agents.policy_rag_agent import run_policy_rag
from claimsphere_ai.schemas.claim_schema import ClaimIntake, ClaimSubmission
from claimsphere_ai.schemas.policy_schema import PolicyVerificationResult, PolicyRAGResult, PolicyCoverageAnalysisResult
from claimsphere_ai.agents.claim_intake_agent import extract_claim
from claimsphere_ai.schemas.damage_schema import DamageAssessment
from claimsphere_ai.agents.damage_assessment_agent import (assess_vehicle_damage,assess_vehicle_damage_from_image,)
from claimsphere_ai.agents.policy_verification_agent import (run_policy_verification,)

from claimsphere_ai.schemas.vehicle_identity_schema import ( VehicleIdentityAssessment,VehicleDatabaseComparison,)
from claimsphere_ai.schemas.investigation_schema import (AccidentConsistencyAssessment,DocumentVerificationAssessment,)
from claimsphere_ai.schemas.fraud_schema import FraudAssessment

from claimsphere_ai.agents.vehicle_identity_agent import (assess_vehicle_identity,)

from claimsphere_ai.services.vehicle_identity_service import (compare_vehicle_identity,)

from claimsphere_ai.database.connection import SessionLocal
from claimsphere_ai.agents.accident_consistency_agent import (assess_accident_consistency,)

from claimsphere_ai.agents.document_verification_agent import (extract_policy_document,)

from claimsphere_ai.services.document_verification_service import (verify_policy_document,)
from claimsphere_ai.agents.fraud_detection_agent import run_fraud_detection

from claimsphere_ai.schemas.investigation_schema import AccidentEvidenceExtraction
from claimsphere_ai.agents.accident_evidence_agent import extract_accident_evidence

from claimsphere_ai.services.privacy_service import redact_sensitive_data

from claimsphere_ai.agents.policy_analysis_agent import run_policy_clause_analysis

from claimsphere_ai.services.repair_bill_service import extract_repair_bill
from claimsphere_ai.services.repair_verification_service import (
    verify_repair_bill,
)

from claimsphere_ai.schemas.repair_bill_schema import ExtractedRepairBill
from claimsphere_ai.schemas.repair_verification_schema import (
    RepairBillVerification,
)

class PolicyGraphState(TypedDict):
    # Initial user inputs
    claim_submission: NotRequired[ClaimSubmission]
    claim_description: NotRequired[str]
    policy_number: NotRequired[str]

    # Optional evidence inputs
    image_paths: NotRequired[list[str]]
    document_path: NotRequired[str]
    accident_evidence_paths: NotRequired[list[str]]
    # Claim Intake Agent output
    claim_details: NotRequired[ClaimIntake]
    accident_date: NotRequired[date]

    # Policy Verification Agent output
    policy_result: NotRequired[PolicyVerificationResult]

    # Policy RAG Agent output
    policy_rag_result: NotRequired[PolicyRAGResult]

    # Policy Clause Analysis Agent output
    policy_analysis_result: NotRequired[PolicyCoverageAnalysisResult]

    # Damage Assessment Agent output
    damage_result: NotRequired[DamageAssessment]

    # Vehicle Identity Agent outputs
    vehicle_identity_result: NotRequired[VehicleIdentityAssessment]
    vehicle_comparison_result: NotRequired[VehicleDatabaseComparison]

    # Accident Circumstances Agent output
    accident_consistency_result: NotRequired[AccidentConsistencyAssessment]
    accident_evidence_results: NotRequired[list[AccidentEvidenceExtraction]]
    # Document Verification Agent output
    document_verification_result: NotRequired[DocumentVerificationAssessment]

    # Final Fraud Detection Agent output
    fraud_result: NotRequired[FraudAssessment]

    # Workflow error
    error: NotRequired[str]

    repair_bill_path: NotRequired[str]
    repair_bill_result: NotRequired[ExtractedRepairBill]
    repair_bill_verification_result: NotRequired[RepairBillVerification]




def claim_intake_node(state: PolicyGraphState):
    """Prepare claim details from structured form data or legacy input."""

    submission = state.get("claim_submission")

    # New workflow: use structured form submission directly
    if submission is not None:
        claim_details = ClaimIntake(
            accident_date=submission.accident_date,
            claim_type=submission.claim_type,
            vehicle_damage=submission.reported_damage,
            accident_description=submission.accident_description,
            missing_information=[],
        )

        return {
            "claim_details": claim_details,
            "accident_date": submission.accident_date,
            "policy_number": submission.policy_number,
            "claim_description": redact_sensitive_data(submission.accident_description),
        }

    # Legacy workflow: retain existing extraction temporarily
    claim_description = redact_sensitive_data(state.get("claim_description", "").strip())

    if not claim_description:
        return {"error": "Claim submission or claim description is missing."}

    claim_details = extract_claim(claim_description)

    updates = {"claim_details": claim_details}

    if claim_details.accident_date is not None:
        updates["accident_date"] = claim_details.accident_date

    return updates




def route_after_claim_intake(state: PolicyGraphState):
    """Decide whether policy verification can proceed."""

    if state.get("error"):
        return "stop"

    policy_number = str(state.get("policy_number") or "").strip()
    accident_date = state.get("accident_date")

    if not policy_number:
        return "stop"

    if accident_date is None:
        return "stop"

    return "verify"




def route_after_policy_verification(state: PolicyGraphState):
    """Stop if the policy is missing or invalid on the accident date."""

    result = state.get("policy_result")

    if result is None or not result.policy_found:
        return "stop"

    if not result.policy_valid_on_accident_date:
        return "stop"

    return "continue"





def stop_investigation_node(state: PolicyGraphState):
    """Stop investigation and explain why."""

    if state.get("error"):
        message = state["error"]

    elif not str(state.get("policy_number") or "").strip():
        message = "Policy number is missing. Investigation stopped."

    elif state.get("accident_date") is None:
        message = "Accident date is missing. Investigation stopped."

    else:
        result = state.get("policy_result")

        if result is None or not result.policy_found:
            message = "Policy number not found in database. Investigation stopped."

        elif not result.policy_valid_on_accident_date:
            if (
                result.start_date is not None
                and state["accident_date"] < result.start_date
            ):
                message = "Accident occurred before the policy start date."

            elif (
                result.end_date is not None
                and state["accident_date"] > result.end_date
            ):
                message = "Policy had expired before the accident date."

            else:
                message = "Policy is invalid on the accident date."
        else:
            message = "Investigation stopped."

    return {"error": message}





def policy_verification_node(state: PolicyGraphState):
    """Verify policy, customer identity and vehicle registration."""

    accident_date = state.get("accident_date")

    if accident_date is None:
        return {
            "policy_result": None,
            "error": "Accident date is missing. Policy verification cannot proceed."
        }

    submission = state.get("claim_submission")

    submitted_customer_name = submission.customer_name if submission else None
    submitted_vehicle_registration = submission.vehicle_registration if submission else None

    result = run_policy_verification(
        policy_number=state["policy_number"],
        accident_date=accident_date,
        submitted_customer_name=submitted_customer_name,
        submitted_vehicle_registration=submitted_vehicle_registration,
    )

    return {"policy_result": result}



def policy_rag_node(state: PolicyGraphState):
    """Retrieve clauses only when insurer and product are compatible."""

    policy_result = state.get("policy_result")

    if policy_result is None or not policy_result.policy_found:
        return {}

    insurer_name = (policy_result.insurer_name or "").strip().lower()
    policy_type = (policy_result.policy_type or "").strip().lower()

    # Current Pinecone index contains SBI General standalone own-damage policy.
    if (
        insurer_name != "sbi general insurance company limited"
        or policy_type != "standalone own damage"
    ):
        return {
            "policy_rag_result": PolicyRAGResult(
                query=(
                    "Policy retrieval skipped: verified insurer or "
                    "policy type does not match the indexed SBI policy."
                ),
                retrieved_clauses=[],
                status="not_found",
            )
        }

    submission = state.get("claim_submission")
    reported_damage = submission.reported_damage if submission else []

    query = (
        "SBI General standalone motor own damage policy for private cars. "
        "Section 2 Coverage: Loss of or damage to the vehicle insured. "
        "Find clauses concerning accidental external damage, exclusions, "
        "depreciation deductions, deductibles, and conditions. "
        f"Reported damage: {reported_damage}"
    )

    result = run_policy_rag(query=query)

    return {"policy_rag_result": result}


def policy_analysis_node(state: PolicyGraphState):
    """Analyse retrieved policy clauses against claim details."""

    policy_rag_result = state.get("policy_rag_result")

    if not policy_rag_result:
        return {
            "error": "Policy RAG result is missing. Policy analysis cannot proceed."
        }

    claim_context = (
        f"Claim description: {state.get('claim_description', '')}\n"
        f"Claim details: {state.get('claim_details', '')}\n"
        f"Policy number: {state.get('policy_number', '')}\n"
        f"Accident date: {state.get('accident_date', '')}"
    )

    result = run_policy_clause_analysis(
        claim_context=claim_context,
        policy_rag_result=policy_rag_result,
    )

    return {"policy_analysis_result": result}

def damage_assessment_node(state: PolicyGraphState):
    """Assess vehicle damage using structured claim details and optional images."""

    image_paths = state.get("image_paths", [])
    submission = state.get("claim_submission")

    reported_damage = (
        submission.reported_damage if submission
        else state.get("claim_details").vehicle_damage
        if state.get("claim_details")
        else []
    )

    claim_description = (
        submission.accident_description if submission
        else state.get("claim_description", "")
    )

    if image_paths:
        damage_result = assess_vehicle_damage_from_image(
            claim_description=claim_description,
            image_paths=image_paths,
            reported_damage=reported_damage,
        )
    else:
        damage_result = assess_vehicle_damage(
            claim_description=claim_description,
            reported_damage=reported_damage,
        )

    return {"damage_result": damage_result}

def vehicle_identity_node(state: PolicyGraphState):
    """Analyse supplied photographs to identify the vehicle."""

    image_paths = state.get("image_paths", [])

    if not image_paths:
        return {
            "vehicle_identity_result": VehicleIdentityAssessment(
                assessment_status="not_performed",
                cross_image_consistency="inconclusive",
                consistency_explanation=(
                    "Vehicle identity assessment was not performed "
                    "because no photographs were supplied."
                ),
                limitations=[
                    "No vehicle photographs were available for verification."
                ],
            )
        }

    result = assess_vehicle_identity(
        image_paths=image_paths
    )

    return {
        "vehicle_identity_result": result
    }

def vehicle_database_comparison_node(state: PolicyGraphState):
    """Compare observed vehicle details with PostgreSQL records."""

    identity_result = state.get("vehicle_identity_result")

    if identity_result is None:
        return {}

    if identity_result.assessment_status == "not_performed":
        return {}

    session = SessionLocal()

    try:
        comparison_result = compare_vehicle_identity(
            session=session,
            policy_number=state["policy_number"],
            assessment=identity_result,
        )

        return {
            "vehicle_comparison_result": comparison_result
        }

    finally:
        session.close()




def accident_consistency_node(state: PolicyGraphState):
    """Check accident circumstances against available evidence."""

    claim_details = state.get("claim_details")

    if claim_details is None:
        return {}

    evidence_results = [extract_accident_evidence(path) for path in state.get("accident_evidence_paths", [])]

    result = assess_accident_consistency(claim_details=claim_details, damage_assessment=state.get("damage_result"), independent_evidence=evidence_results, policy_result=state.get("policy_result"))

    return {"accident_evidence_results": evidence_results, "accident_consistency_result": result}

def document_verification_node(state: PolicyGraphState):
    """Extract and verify policy document information."""

    document_path = state.get("document_path")

    if not document_path:
        return {
            "document_verification_result": DocumentVerificationAssessment(
                assessment_status="incomplete",
                check_result="inconclusive",
                document_type="not_provided",
                assessment_summary=(
                    "Document verification was not performed "
                    "because no document was supplied."
                ),
                limitations=[
                    "No claim document was available for extraction or verification."
                ],
            )
        }

    document = extract_policy_document(pdf_path=document_path)

    session = SessionLocal()

    try:
        result = verify_policy_document(session=session, document=document)
        return {"document_verification_result": result}

    finally:
        session.close()

def repair_bill_verification_node(state: PolicyGraphState):
    """Extract and verify repair bill details against assessed vehicle damage."""

    repair_bill_path = state.get("repair_bill_path")

    if not repair_bill_path:
        return {}

    repair_bill = extract_repair_bill(pdf_path=repair_bill_path)

    damage_result = state.get("damage_result")

    if not damage_result:
        return {
            "repair_bill_result": repair_bill,
        }

    verification = verify_repair_bill(
        repair_bill=repair_bill,
        damage_assessment=damage_result,
    )

    return {
        "repair_bill_result": repair_bill,
        "repair_bill_verification_result": verification,
    }


def fraud_detection_node(state: PolicyGraphState):
    """Combine investigation results and assess potential fraud indicators."""

    result = run_fraud_detection(
        policy_result=state.get("policy_result"),
        vehicle_identity=state.get("vehicle_identity_result"),
        vehicle_comparison=state.get("vehicle_comparison_result"),
        damage_assessment=state.get("damage_result"),
        accident_consistency=state.get("accident_consistency_result"),
        document_verification=state.get("document_verification_result"),
        repair_bill_verification=state.get("repair_bill_verification_result"),
    )

    return {"fraud_result": result}

# Create the graph
builder = StateGraph(PolicyGraphState)

# Register nodes
builder.add_node("claim_intake", claim_intake_node)
builder.add_node("policy_verification", policy_verification_node)
builder.add_node("policy_rag", policy_rag_node)
builder.add_node("policy_analysis", policy_analysis_node)
builder.add_node("stop_investigation", stop_investigation_node)
builder.add_node("damage_assessment", damage_assessment_node)
builder.add_node("vehicle_identity", vehicle_identity_node)
builder.add_node("vehicle_database_comparison", vehicle_database_comparison_node)
builder.add_node("accident_consistency", accident_consistency_node)
builder.add_node("document_verification", document_verification_node)
builder.add_node("fraud_detection", fraud_detection_node)
builder.add_node("repair_bill_verification",repair_bill_verification_node,)
# Starting point
builder.add_edge(START, "claim_intake")

# Route after claim intake
builder.add_conditional_edges("claim_intake", route_after_claim_intake, {"verify": "policy_verification", "stop": "stop_investigation"})

# Route after policy verification
builder.add_conditional_edges("policy_verification", route_after_policy_verification, {"continue": "policy_rag", "stop": "stop_investigation"})
# Connect investigation stages
builder.add_edge("damage_assessment", "vehicle_identity")
builder.add_edge("vehicle_identity", "vehicle_database_comparison")
builder.add_edge("vehicle_database_comparison", "accident_consistency")
builder.add_edge("accident_consistency", "document_verification")
builder.add_edge("document_verification", "repair_bill_verification")
builder.add_edge("repair_bill_verification", "fraud_detection")
builder.add_edge("policy_rag", "policy_analysis")
builder.add_edge("policy_analysis", "damage_assessment")
# End workflow
builder.add_edge("stop_investigation", END)
builder.add_edge("fraud_detection", END)

# Compile workflow
policy_graph = builder.compile()



