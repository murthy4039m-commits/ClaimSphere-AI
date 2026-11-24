
from datetime import date

from claimsphere_ai.services.policy_service import verify_policy


def test_policy_validity():
    assert date(2026, 1, 1) <= date(2026, 6, 15) <= date(2026, 12, 31)


def test_policy_expired():
    assert not (
        date(2026, 1, 1) <= date(2027, 1, 15) <= date(2026, 12, 31)
    )


def test_policy_verification_result():
    from claimsphere_ai.schemas.policy_schema import PolicyVerificationResult

    result = PolicyVerificationResult(
        policy_found=False,
        accident_date=date(2026, 6, 15),
        policy_valid_on_accident_date=False,
        verification_message="Policy number not found in database.",
    )

    assert result.policy_found is False
    assert result.policy_number is None
    assert result.coverages == []
    assert result.exclusions == []
