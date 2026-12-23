from unittest.mock import patch

from fastapi.testclient import TestClient

from claimsphere_ai.api.main import app

import pytest

import json

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to ClaimSphere AI",
        "status": "running",
    }


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


@patch("claimsphere_ai.api.main.generate_final_report")
@patch("claimsphere_ai.api.main.policy_graph.invoke")
def test_investigate_claim_success(mock_invoke, mock_report):
    mock_invoke.return_value = {"fraud_result": None}
    mock_report.return_value = "reports/test_report.pdf"

    with patch(
        "claimsphere_ai.api.main.FileResponse"
    ) as mock_file_response:
        mock_file_response.return_value = "PDF_RESPONSE"

        response = client.post(
            "/claims/investigate",
            json={
                "customer_name": "Rahul Sharma",
                "policy_number": "POL-2026-10001",
                "vehicle_registration": "WB12AB1234",
                "accident_date": "2026-06-15",
                "accident_location": "Kolkata",
                "claim_type": "Accidental Damage",
                "accident_description": "Front collision",
                "reported_damage": ["front bumper", "bonnet"],
            },
        )

    assert response.status_code == 200
    mock_invoke.assert_called_once()
    mock_report.assert_called_once_with(mock_invoke.return_value)


@patch("claimsphere_ai.api.main.policy_graph.invoke")
def test_investigate_claim_error(mock_invoke):
    mock_invoke.side_effect = RuntimeError("Test failure")

    response = client.post(
        "/claims/investigate",
        json={
            "customer_name": "Rahul Sharma",
            "policy_number": "POL-2026-10001",
            "vehicle_registration": "WB12AB1234",
            "accident_date": "2026-06-15",
            "accident_location": "Kolkata",
            "claim_type": "Accidental Damage",
            "accident_description": "Front collision",
            "reported_damage": ["front bumper", "bonnet"],
        },
    )

    assert response.json()["detail"] == (
    "Claim investigation failed due to an internal server error.")
    assert "Test failure" not in response.json()["detail"]


def test_investigate_claim_missing_required_fields():
    response = client.post(
        "/claims/investigate",
        json={},
    )

    assert response.status_code == 422


def test_investigate_claim_invalid_date():
    response = client.post(
        "/claims/investigate",
        json={
            "customer_name": "Rahul Sharma",
            "policy_number": "POL-2026-10001",
            "vehicle_registration": "WB12AB1234",
            "accident_date": "invalid-date",
            "accident_location": "Kolkata",
            "claim_type": "Accidental Damage",
            "accident_description": "Front collision",
            "reported_damage": ["front bumper"],
        },
    )

    assert response.status_code == 422


def test_investigate_claim_short_customer_name():
    response = client.post(
        "/claims/investigate",
        json={
            "customer_name": "R",
            "policy_number": "POL-2026-10001",
            "vehicle_registration": "WB12AB1234",
            "accident_date": "2026-06-15",
            "accident_location": "Kolkata",
            "claim_type": "Accidental Damage",
            "accident_description": "Front collision",
            "reported_damage": ["front bumper"],
        },
    )

    assert response.status_code == 422



def test_investigate_claim_rejects_whitespace_customer_name():
    response = client.post(
        "/claims/investigate",
        json={
            "customer_name": "   ",
            "policy_number": "POL-2026-10001",
            "vehicle_registration": "WB12AB1234",
            "accident_date": "2026-06-15",
            "accident_location": "Kolkata",
            "claim_type": "Accidental Damage",
            "accident_description": "Front collision with another vehicle",
            "reported_damage": ["front bumper"],
        },
    )

    assert response.status_code == 422


def test_claim_submission_strips_surrounding_whitespace():
    from claimsphere_ai.schemas.claim_schema import ClaimSubmission

    submission = ClaimSubmission(
        customer_name=" Rahul Sharma ",
        policy_number=" POL-2026-10001 ",
        vehicle_registration=" WB12AB1234 ",
        accident_date="2026-06-15",
        accident_location=" Kolkata ",
        claim_type=" Accidental Damage ",
        accident_description=" Front collision with another vehicle ",
    )

    assert submission.customer_name == "Rahul Sharma"
    assert submission.policy_number == "POL-2026-10001"
    assert submission.vehicle_registration == "WB12AB1234"
    assert submission.accident_location == "Kolkata"
    assert submission.claim_type == "Accidental Damage"
    assert submission.accident_description == "Front collision with another vehicle"

def test_claim_rejects_blank_damage_description():
    from claimsphere_ai.schemas.claim_schema import ClaimSubmission
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        ClaimSubmission(
            customer_name="Rahul Sharma",
            policy_number="POL-2026-10001",
            vehicle_registration="WB12AB1234",
            accident_date="2026-06-15",
            accident_location="Kolkata",
            claim_type="Accidental Damage",
            accident_description="Front collision with another vehicle",
            reported_damage=["   "],
        )
def test_claim_strips_damage_description_whitespace():
    from claimsphere_ai.schemas.claim_schema import ClaimSubmission

    submission = ClaimSubmission(
        customer_name="Rahul Sharma",
        policy_number="POL-2026-10001",
        vehicle_registration="WB12AB1234",
        accident_date="2026-06-15",
        accident_location="Kolkata",
        claim_type="Accidental Damage",
        accident_description="Front collision with another vehicle",
        reported_damage=[" front bumper ", " bonnet "],
    )

    assert submission.reported_damage == ["front bumper", "bonnet"]

@patch("claimsphere_ai.api.main.generate_final_report")
@patch("claimsphere_ai.api.main.policy_graph.invoke")
def test_investigate_claim_with_repair_bill_success(mock_invoke, mock_report):
    mock_invoke.return_value = {"fraud_result": None}
    mock_report.return_value = "reports/test_report.pdf"
    claim_data = {"customer_name": "Rahul Sharma", "policy_number": "POL-2026-10001", "vehicle_registration": "WB12AB1234", "accident_date": "2026-06-15", "accident_location": "Kolkata", "claim_type": "Accidental Damage", "accident_description": "Front collision", "reported_damage": ["front bumper", "bonnet"]}
    with patch("claimsphere_ai.api.main.FileResponse", return_value="PDF_RESPONSE"):
        response = client.post("/claims/investigate-with-repair-bill", data={"claim_data": json.dumps(claim_data)}, files={"repair_bill": ("repair.pdf", b"%PDF-1.4 test", "application/pdf")})
    assert response.status_code == 200
    assert mock_invoke.call_args.kwargs["input"]["repair_bill_path"] if "input" in mock_invoke.call_args.kwargs else mock_invoke.called
    mock_report.assert_called_once_with(mock_invoke.return_value)


def test_repair_bill_endpoint_rejects_invalid_claim_data():
    response = client.post("/claims/investigate-with-repair-bill", data={"claim_data": "invalid"}, files={"repair_bill": ("repair.pdf", b"%PDF-1.4 test", "application/pdf")})
    assert response.status_code == 422


def test_repair_bill_endpoint_rejects_invalid_pdf():
    claim_data = {"customer_name": "Rahul Sharma", "policy_number": "POL-2026-10001", "vehicle_registration": "WB12AB1234", "accident_date": "2026-06-15", "accident_location": "Kolkata", "claim_type": "Accidental Damage", "accident_description": "Front collision", "reported_damage": ["front bumper"]}
    response = client.post("/claims/investigate-with-repair-bill", data={"claim_data": json.dumps(claim_data)}, files={"repair_bill": ("repair.pdf", b"not a pdf", "application/pdf")})
    assert response.status_code == 400