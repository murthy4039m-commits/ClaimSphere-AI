
from datetime import date

from claimsphere_ai.database.connection import SessionLocal
from claimsphere_ai.services.policy_service import (
    get_policy_by_number,
    check_policy_validity,
)

session = SessionLocal()

try:
    policy = get_policy_by_number(
        session,
        "POL-2026-10001",
    )

    if policy:
        accident_date = date(2027, 1, 15)

        is_valid = check_policy_validity(
            policy,
            accident_date,
        )

        print("Policy:", policy.policy_number)
        print("Accident Date:", accident_date)
        print("Within Policy Period:", is_valid)

finally:
    session.close()
