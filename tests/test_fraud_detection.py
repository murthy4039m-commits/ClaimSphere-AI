from types import SimpleNamespace

from claimsphere_ai.agents.fraud_detection_agent import run_fraud_detection


def all_clear_inputs():
    return {
        "policy_result": SimpleNamespace(
            policy_found=True,
            policy_valid_on_accident_date=True,
            vehicle_registration_status="match",
            customer_identity_status="match",
        ),
        "vehicle_comparison": SimpleNamespace(
            policy_found=True,
            registration_match="match",
            manufacturer_match="match",
            model_match="match",
            verification_flags=[],
        ),
        "damage_assessment": SimpleNamespace(discrepancies=[]),
        "accident_consistency": SimpleNamespace(
            check_result="clear",
            inconsistencies=[],
            limitations=[],
        ),
        "document_verification": SimpleNamespace(
            check_result="clear",
            findings=[],
            limitations=[],
        ),
    }


def test_all_checks_clear_returns_low_risk():
    result = run_fraud_detection(**all_clear_inputs())
    print(result.check_results)
    assert result.risk_level == "low"
    assert result.assessment_status == "completed"

def test_medium_indicator_returns_medium_risk():
    inputs = all_clear_inputs()
    inputs["policy_result"].policy_valid_on_accident_date = False
    inputs["policy_result"].accident_date = "2026-11-20"
    inputs["policy_result"].start_date = "2026-12-01"
    inputs["policy_result"].end_date = "2027-12-01"

    result = run_fraud_detection(**inputs)

    assert result.risk_level == "medium"


def test_high_indicator_returns_high_risk():
    inputs = all_clear_inputs()
    inputs["vehicle_comparison"].registration_match = "mismatch"
    inputs["vehicle_comparison"].verification_flags = [
        "Observed registration differs from policy registration."
    ]

    result = run_fraud_detection(**inputs)

    assert result.risk_level == "high"


def test_inconclusive_checks_without_indicators_return_undetermined():
    result = run_fraud_detection()

    assert result.risk_level == "undetermined"
    assert result.assessment_status == "incomplete"