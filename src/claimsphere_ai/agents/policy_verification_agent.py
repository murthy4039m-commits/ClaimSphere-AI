
from datetime import date

from claimsphere_ai.database.connection import SessionLocal
from claimsphere_ai.services.policy_service import verify_policy


def run_policy_verification(policy_number: str, accident_date: date, submitted_customer_name: str | None = None, submitted_vehicle_registration: str | None = None):
    """Run policy, customer identity and vehicle registration verification."""

    session = SessionLocal()

    try:
        result = verify_policy(
            session=session,
            policy_number=policy_number,
            accident_date=accident_date,
            submitted_customer_name=submitted_customer_name,
            submitted_vehicle_registration=submitted_vehicle_registration,
        )

        return result

    finally:
        session.close()
