
from claimsphere_ai.database.connection import SessionLocal
from claimsphere_ai.services.policy_service import (
    get_policy_by_number,
    get_policy_coverages,
)

session = SessionLocal()

try:
    policy = get_policy_by_number(
        session,
        "POL-2026-10001",
    )

    if policy:
        coverages = get_policy_coverages(policy)

        print("Policy:", policy.policy_number)
        print("\nAvailable Coverages:")

        for coverage in coverages:
            print("Coverage:", coverage.coverage_name)
            print("Limit: ₹", coverage.coverage_limit)
            print("Deductible: ₹", coverage.deductible)
            print("---")

finally:
    session.close()
