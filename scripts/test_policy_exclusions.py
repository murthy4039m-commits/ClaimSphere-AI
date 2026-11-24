
from claimsphere_ai.database.connection import SessionLocal
from claimsphere_ai.services.policy_service import (
    get_policy_by_number,
    get_policy_exclusions,
)

session = SessionLocal()

try:
    policy = get_policy_by_number(
        session,
        "POL-2026-10001",
    )

    if policy:
        exclusions = get_policy_exclusions(policy)

        print("Policy:", policy.policy_number)
        print("\nPolicy Exclusions:")

        for exclusion in exclusions:
            print("Exclusion:", exclusion.exclusion_name)
            print("Description:", exclusion.description)
            print("---")

finally:
    session.close()
