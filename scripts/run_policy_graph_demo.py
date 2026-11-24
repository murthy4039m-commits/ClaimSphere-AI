
from claimsphere_ai.graph.policy_graph import policy_graph


result = policy_graph.invoke(
    {
        "claim_description": (
            "My Maruti Suzuki Swift met with an accident "
            "on 15 June 2026. The front bumper and bonnet "
            "were damaged."
        ),
        "policy_number": "POL-2026-10001",
    }
)

claim = result["claim_details"]

print("\n===== CLAIMSPHERE MULTI-AGENT RESULT =====")

print("\nCLAIM INTAKE:")
print(f"Accident Date: {claim.accident_date}")
print(f"Claim Type: {claim.claim_type}")
print(f"Accident Description: {claim.accident_description}")
print(f"Damaged Components: {claim.vehicle_damage}")

print("\nPOLICY VERIFICATION:")

if result.get("policy_result") is None:
    print(f"Verification not completed: {result.get('error')}")
else:
    policy = result["policy_result"]

    print(f"Policy Number: {policy.policy_number}")
    print(f"Customer: {policy.customer_name}")
    print(f"Vehicle: {policy.vehicle_registration}")
    print(f"Policy Valid: {policy.policy_valid_on_accident_date}")
    print(f"Message: {policy.verification_message}")

    print("\nCOVERAGES:")
    for coverage in policy.coverages:
        print(f"- {coverage.coverage_name}: ₹{coverage.coverage_limit}")

    print("\nEXCLUSIONS:")
    for exclusion in policy.exclusions:
        print(f"- {exclusion.exclusion_name}")
