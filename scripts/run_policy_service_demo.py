
from claimsphere_ai.database.connection import SessionLocal
from claimsphere_ai.services.policy_service import get_policy_by_number

session = SessionLocal()

try:
    policy = get_policy_by_number(
        session,
        "POL-2026-10001",
    )

    if policy:
        print("Policy found!")
        print("Policy Number:", policy.policy_number)
        print("Insurer:", policy.insurer_name)
        print("Policy Type:", policy.policy_type)
        print("Sum Insured:", policy.sum_insured)
    else:
        print("Policy not found.")

finally:
    session.close()
