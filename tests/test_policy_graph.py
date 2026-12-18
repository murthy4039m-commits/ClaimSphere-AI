from datetime import date
from claimsphere_ai.graph.policy_graph import stop_investigation_node
from claimsphere_ai.graph.policy_graph import (
    route_after_policy_verification,
)
from claimsphere_ai.schemas.policy_schema import PolicyVerificationResult

from unittest.mock import patch, MagicMock

from claimsphere_ai.graph.policy_graph import damage_assessment_node
from claimsphere_ai.schemas.claim_schema import ClaimSubmission

from claimsphere_ai.graph.policy_graph import vehicle_identity_node
from claimsphere_ai.graph.policy_graph import vehicle_database_comparison_node

from claimsphere_ai.agents.accident_consistency_agent import (assess_accident_consistency,)

from unittest.mock import patch

from claimsphere_ai.schemas.claim_schema import ClaimIntake
from claimsphere_ai.schemas.investigation_schema import (
    AccidentConsistencyAssessment,
)
from claimsphere_ai.graph.policy_graph import document_verification_node

from claimsphere_ai.graph.policy_graph import policy_rag_node

def make_policy_result(valid: bool) -> PolicyVerificationResult:
    return PolicyVerificationResult(
        policy_found=True,
        policy_number="POL-2026-10001",
        accident_date=date(2026, 6, 15),
        policy_valid_on_accident_date=valid,
        verification_message="Test policy verification",
    )


def test_invalid_policy_stops_investigation():
    state = {"policy_result": make_policy_result(False)}

    assert route_after_policy_verification(state) == "stop"


def test_valid_policy_continues_investigation():
    state = {"policy_result": make_policy_result(True)}

    assert route_after_policy_verification(state) == "continue"


def test_missing_policy_stops_investigation():
    assert route_after_policy_verification({}) == "stop"


def test_policy_not_found_stop_message():
    state = {
        "policy_number": "POL-INVALID",
        "accident_date": date(2026, 6, 15),
        "policy_result": PolicyVerificationResult(
            policy_found=False,
            accident_date=date(2026, 6, 15),
            policy_valid_on_accident_date=False,
            verification_message="Policy not found",
        ),
    }

    result = stop_investigation_node(state)

    assert result["error"] == (
        "Policy number not found in database. Investigation stopped."
    )


def test_accident_before_policy_start_date():
    state = {
        "policy_number": "POL-2026-10001",
        "accident_date": date(2025, 12, 15),
        "policy_result": PolicyVerificationResult(
            policy_found=True,
            accident_date=date(2025, 12, 15),
            policy_valid_on_accident_date=False,
            start_date=date(2026, 1, 1),
            end_date=date(2026, 12, 31),
            verification_message="Policy not yet active",
        ),
    }

    result = stop_investigation_node(state)

    assert result["error"] == (
        "Accident occurred before the policy start date."
    )


def test_accident_after_policy_expiry():
    state = {
        "policy_number": "POL-2026-10001",
        "accident_date": date(2027, 1, 15),
        "policy_result": PolicyVerificationResult(
            policy_found=True,
            accident_date=date(2027, 1, 15),
            policy_valid_on_accident_date=False,
            start_date=date(2026, 1, 1),
            end_date=date(2026, 12, 31),
            verification_message="Policy expired",
        ),
    }

    result = stop_investigation_node(state)

    assert result["error"] == (
        "Policy had expired before the accident date."
    )


@patch("claimsphere_ai.graph.policy_graph.assess_vehicle_damage")
def test_structured_claim_without_images(mock_assess):
    mock_assess.return_value = MagicMock()

    submission = ClaimSubmission(
        customer_name="Rahul Sharma",
        policy_number="POL-2026-10001",
        vehicle_registration="WB12AB1234",
        accident_date=date(2026, 6, 15),
        accident_location="Kolkata",
        claim_type="Accidental Damage",
        accident_description="Vehicle damaged in an accident.",
        reported_damage=["front bumper", "bonnet"],
    )

    state = {
        "claim_submission": submission,
        "claim_details": None,
        "image_paths": [],
    }

    damage_assessment_node(state)

    mock_assess.assert_called_once_with(
        claim_description="Vehicle damaged in an accident.",
        reported_damage=["front bumper", "bonnet"],
    )

@patch("claimsphere_ai.graph.policy_graph.assess_vehicle_damage_from_image")
def test_structured_claim_with_images(mock_assess):
    mock_assess.return_value = MagicMock()

    submission = ClaimSubmission(
        customer_name="Rahul Sharma",
        policy_number="POL-2026-10001",
        vehicle_registration="WB12AB1234",
        accident_date=date(2026, 6, 15),
        accident_location="Kolkata",
        claim_type="Accidental Damage",
        accident_description="Vehicle damaged in an accident.",
        reported_damage=["front bumper", "bonnet"],
    )

    image_paths = ["front.jpg", "left_side.jpg"]

    state = {
        "claim_submission": submission,
        "claim_details": None,
        "image_paths": image_paths,
    }

    damage_assessment_node(state)

    mock_assess.assert_called_once_with(
        claim_description="Vehicle damaged in an accident.",
        image_paths=image_paths,
        reported_damage=["front bumper", "bonnet"],
    )

def test_vehicle_identity_without_images():
    state = {"image_paths": []}

    result = vehicle_identity_node(state)

    assessment = result["vehicle_identity_result"]

    assert assessment.assessment_status == "not_performed"
    assert assessment.cross_image_consistency == "inconclusive"
    assert assessment.image_observations == []
    assert assessment.limitations


def test_vehicle_database_comparison_skipped_without_images():
    from claimsphere_ai.schemas.vehicle_identity_schema import (
        VehicleIdentityAssessment,
    )

    state = {
        "policy_number": "POL-2026-10001",
        "vehicle_identity_result": VehicleIdentityAssessment(
            assessment_status="not_performed",
            cross_image_consistency="inconclusive",
            consistency_explanation="No photographs supplied.",
            limitations=["No vehicle photographs available."],
        ),
    }

    result = vehicle_database_comparison_node(state)

    assert result == {}


@patch(
    "claimsphere_ai.agents.accident_consistency_agent.get_structured_llm"
)
def test_accident_consistency_without_independent_evidence(mock_llm):
    mock_llm.return_value.invoke.return_value = (
        AccidentConsistencyAssessment(
            assessment_status="completed",
            check_result="clear",
            assessment_summary="No inconsistency identified.",
        )
    )

    claim_details = ClaimIntake(
        accident_date=date(2026, 6, 15),
        claim_type="Accidental Damage",
        accident_description="Vehicle damaged in an accident.",
        vehicle_damage=["front bumper", "bonnet"],
    )

    result = assess_accident_consistency(
        claim_details=claim_details,
        independent_evidence=[],
    )

    assert result.assessment_status == "incomplete"
    assert result.check_result == "inconclusive"
    assert any(
        "No independent accident evidence" in item
        for item in result.limitations
    )


def test_document_verification_without_document():
    state = {"document_path": None}

    result = document_verification_node(state)

    assessment = result["document_verification_result"]

    assert assessment.assessment_status == "incomplete"
    assert assessment.check_result == "inconclusive"
    assert assessment.document_type == "not_provided"
    assert assessment.limitations


@patch("claimsphere_ai.graph.policy_graph.run_policy_rag")
def test_policy_rag_skips_when_insurer_does_not_match(mock_rag):
    state = {
        "policy_result": PolicyVerificationResult(
            policy_found=True,
            policy_number="POL-2026-10001",
            insurer_name="Synthetic General Insurance Ltd.",
            policy_type="Comprehensive",
            accident_date=date(2026, 6, 15),
            policy_valid_on_accident_date=True,
            verification_message="Policy is valid.",
        )
    }

    result = policy_rag_node(state)

    assert result["policy_rag_result"].status == "not_found"
    assert result["policy_rag_result"].retrieved_clauses == []
    assert "skipped" in result["policy_rag_result"].query.lower()

    mock_rag.assert_not_called()

def test_stop_investigation_with_missing_policy_dates():
    state = {
        "policy_number": "POL-2026-10001",
        "accident_date": date(2026, 6, 15),
        "policy_result": PolicyVerificationResult(
            policy_found=True,
            policy_number="POL-2026-10001",
            start_date=None,
            end_date=None,
            accident_date=date(2026, 6, 15),
            policy_valid_on_accident_date=False,
            verification_message="Policy validity could not be confirmed.",
        ),
    }

    result = stop_investigation_node(state)

    assert result["error"] == "Policy is invalid on the accident date."


