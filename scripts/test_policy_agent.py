
from datetime import date

from claimsphere_ai.agents.policy_verification_agent import (
    run_policy_verification,
)


result = run_policy_verification(
    policy_number="POL-2026-10001",
    accident_date=date(2026, 6, 15),
)

print("\n===== POLICY VERIFICATION AGENT =====")

print("Policy Found:", result.policy_found)
print("Policy Number:", result.policy_number)
print("Customer:", result.customer_name)
print("Vehicle:", result.vehicle_registration)


print("Policy Start Date:", result.start_date)
print("Policy End Date:", result.end_date)
print("Accident Date:", result.accident_date)
print("Policy Valid:", result.policy_valid_on_accident_date)



print("\nCoverages:")
for coverage in result.coverages:
    print("Coverage:", coverage.coverage_name)
    print("Limit: ₹", coverage.coverage_limit)
    print("Deductible: ₹", coverage.deductible)
    print("---")



print("\nExclusions:")
for exclusion in result.exclusions:
    print("Exclusion:", exclusion.exclusion_name)
    print("Description:", exclusion.description)
    print("---")


print("\nVerification Message:", result.verification_message)
