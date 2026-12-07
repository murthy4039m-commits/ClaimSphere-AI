from claimsphere_ai.graph.policy_graph import policy_graph
from datetime import date
from claimsphere_ai.schemas.claim_schema import ClaimSubmission
from langchain_core.tracers.langchain import wait_for_all_tracers
from langsmith import Client, tracing_context


claim_description = (
    "My Maruti Suzuki Swift met with an accident on 15 June 2026. "
    "The front bumper and bonnet were damaged. "
    "I am submitting photographs and my policy document."
)

def redact_image_inputs(data):
    if isinstance(data, dict):
        return {key: redact_image_inputs(value) for key, value in data.items()}
    if isinstance(data, list):
        return [redact_image_inputs(item) for item in data]
    if isinstance(data, str) and data.startswith("data:image/") and ";base64," in data:
        return "[IMAGE DATA REDACTED]"
    return data

langsmith_client = Client(anonymizer=redact_image_inputs, max_batch_size_bytes=5_242_880)
with tracing_context(project_name="ClaimSphere-AI-Development", client=langsmith_client):
    
    result = policy_graph.invoke({
        "claim_submission": ClaimSubmission(
            customer_name="Rahul Sharma",
            policy_number="POL-2026-10001",
            vehicle_registration="WB12AB1234",
            accident_date=date(2026, 6, 15),
            accident_location="Kolkata",
            claim_type="Accidental Damage",
            accident_description=claim_description,
            reported_damage=["front bumper", "bonnet"],
        ),
        "image_paths": [
            "data/sample_claims/multi_view/optimized/front.jpg",
            "data/sample_claims/multi_view/optimized/rear.jpg",
            "data/sample_claims/multi_view/optimized/left_side.jpg",
            "data/sample_claims/multi_view/optimized/right_side.jpg",
        ],
        "document_path": "data/sample_documents/sample_claim_document.pdf",
    })
wait_for_all_tracers()
langsmith_client.flush()

print("\n===== CLAIMSPHERE COMPLETE GRAPH WORKFLOW =====")

print("\n===== POLICY VERIFICATION =====")
policy = result.get("policy_result")
if policy:
    print("Policy Found:", policy.policy_found)
    print("Policy Valid:", policy.policy_valid_on_accident_date)

print("\n===== DAMAGE ASSESSMENT =====")
damage = result.get("damage_result")
if damage:
    print("Assessment Method:", damage.assessment_method)
    print("Damage Summary:", damage.damage_summary)

print("\n===== VEHICLE IDENTITY =====")
identity = result.get("vehicle_identity_result")
if identity:
    print("Cross-image Consistency:", identity.cross_image_consistency)

comparison = result.get("vehicle_comparison_result")
if comparison:
    print("Registration Match:", comparison.registration_match)
    print("Manufacturer Match:", comparison.manufacturer_match)
    print("Model Match:", comparison.model_match)

print("\n===== ACCIDENT CIRCUMSTANCES =====")
accident = result.get("accident_consistency_result")
if accident:
    print("Check Result:", accident.check_result)
    print("Summary:", accident.assessment_summary)

print("\n===== DOCUMENT VERIFICATION =====")
document = result.get("document_verification_result")
if document:
    print("Check Result:", document.check_result)
    print("Summary:", document.assessment_summary)

print("\n===== FINAL FRAUD ASSESSMENT =====")
fraud = result.get("fraud_result")
if fraud:
    print("Risk Level:", fraud.risk_level)
    print("Assessment Status:", fraud.assessment_status)
    print("Human Review Required:", fraud.human_review_required)

    print("\n===== FRAUD CHECK DETAILS =====")
    for check in fraud.check_details:
        print("\nCheck:", check.check_name)
        print("Status:", check.status)
        print("Explanation:", check.explanation)
        print("Supporting Evidence:", check.supporting_evidence)
    for indicator in fraud.fraud_indicators:
        print("\nIndicator:", indicator.indicator_name)
        print("Severity:", indicator.severity)
        print("Evidence:", indicator.supporting_evidence)

    print("\nLimitations:", fraud.limitations)

print("\n===== WORKFLOW ERROR =====")
print(result.get("error"))


print("\nWaiting for LangSmith traces to finish uploading...")
wait_for_all_tracers()
print("LangSmith tracing upload wait completed.")