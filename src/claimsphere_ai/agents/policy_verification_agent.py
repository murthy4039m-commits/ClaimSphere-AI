
from datetime import date

from claimsphere_ai.database.connection import SessionLocal
from claimsphere_ai.services.policy_service import verify_policy


def run_policy_verification(
    policy_number: str,
    accident_date: date,
):
    """
    Run policy verification using the existing policy service.
    """

    session = SessionLocal()

    try:
        result = verify_policy(
            session=session,
            policy_number=policy_number,
            accident_date=accident_date,
        )

        return result

    finally:
        session.close()
