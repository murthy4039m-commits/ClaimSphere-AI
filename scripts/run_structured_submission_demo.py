
from datetime import date

from claimsphere_ai.graph.policy_graph import policy_graph
from claimsphere_ai.schemas.claim_schema import ClaimSubmission

submission = ClaimSubmission(
    customer_name="Rahul Sharma",
    policy_number="POL-2026-10001",
    vehicle_registration="WB12AB1234",
    accident_date=date(2026, 6, 15),
    accident_location="Kolkata",
    claim_type="Motor Own Damage",
    accident_description="My car was involved in an accident in Kolkata. The front bumper and bonnet were damaged.",
    reported_damage=["Front bumper", "Bonnet"],
)

image_paths = [
    "data/sample_claims/multi_view/optimized/front.jpg",
    "data/sample_claims/multi_view/optimized/rear.jpg",
    "data/sample_claims/multi_view/optimized/left_side.jpg",
    "data/sample_claims/multi_view/optimized/right_side.jpg",
]

result = policy_graph.invoke({"claim_submission": submission, "image_paths": image_paths})

print("\n===== STRUCTURED CLAIM SUBMISSION TEST =====")
print("Customer:", submission.customer_name)
print("Policy:", result.get("policy_result"))
print("Accident date:", result.get("accident_date"))
print("Claim details:", result.get("claim_details"))
print("Damage assessment:", result.get("damage_result"))
print("Workflow error:", result.get("error"))
print("Fraud assessment:", result.get("fraud_result"))
