
from datetime import date

from claimsphere_ai.database.connection import SessionLocal
from claimsphere_ai.services.policy_service import verify_policy

session = SessionLocal()

try:
    print("\n===== TEST 1: EXPIRED POLICY DATE =====")

    expired = verify_policy(
        session,
        "POL-2026-10001",
        date(2027, 1, 15),
    )

    print("Policy Found:", expired.policy_found)
    print("Policy Valid:", expired.policy_valid_on_accident_date)
    print("Message:", expired.verification_message)

    print("\n===== TEST 2: UNKNOWN POLICY =====")

    unknown = verify_policy(
        session,
        "POL-UNKNOWN-999",
        date(2026, 6, 15),
    )

    print("Policy Found:", unknown.policy_found)
    print("Policy Valid:", unknown.policy_valid_on_accident_date)
    print("Message:", unknown.verification_message)

finally:
    session.close()
