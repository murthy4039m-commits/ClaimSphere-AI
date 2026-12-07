from claimsphere_ai.schemas.vehicle_identity_schema import (
    VehicleIdentityAssessment,
    VehicleImageObservation,
)


def test_vehicle_identity_schema_match():
    assessment = VehicleIdentityAssessment(
        image_observations=[
            VehicleImageObservation(
                image_reference="front.jpg",
                registration_number="WB12AB1234",
                registration_readability="clear",
                manufacturer="Maruti Suzuki",
                model="Swift",
                colour="White",
                body_style="Hatchback",
                confidence=0.95,
            ),
            VehicleImageObservation(
                image_reference="rear.jpg",
                registration_number="WB12AB1234",
                registration_readability="clear",
                manufacturer="Maruti Suzuki",
                model="Swift",
                colour="White",
                body_style="Hatchback",
                confidence=0.95,
            ),
        ],
        cross_image_consistency="consistent",
        consistency_explanation="Both images show the same vehicle.",
    )

    assert assessment.cross_image_consistency == "consistent"
    assert len(assessment.image_observations) == 2

    for observation in assessment.image_observations:
        assert observation.registration_number == "WB12AB1234"
        assert observation.manufacturer == "Maruti Suzuki"
        assert observation.model == "Swift"


from claimsphere_ai.database.connection import SessionLocal
from claimsphere_ai.services.vehicle_identity_service import (
    compare_vehicle_identity,
)


def test_vehicle_identity_database_mismatch():
    assessment = VehicleIdentityAssessment(
        image_observations=[
            VehicleImageObservation(
                image_reference="front.jpg",
                registration_number="AB-12-CDE",
                registration_readability="clear",
                manufacturer="Honda",
                model="Accord",
                colour="Grey",
                body_style="Sedan",
                confidence=0.95,
            )
        ],
        cross_image_consistency="consistent",
        consistency_explanation="Photograph shows a consistent vehicle.",
    )

    session = SessionLocal()

    try:
        result = compare_vehicle_identity(
            session=session,
            policy_number="POL-2026-10001",
            assessment=assessment,
        )
    finally:
        session.close()

    assert result.policy_found is True
    assert result.registration_match == "mismatch"
    assert result.manufacturer_match == "mismatch"
    assert result.model_match == "mismatch"
    assert len(result.verification_flags) >= 3


def test_unreadable_registration_is_inconclusive():
    assessment = VehicleIdentityAssessment(
        image_observations=[
            VehicleImageObservation(
                image_reference="front.jpg",
                registration_number=None,
                registration_readability="unreadable",
                manufacturer="Maruti Suzuki",
                model="Swift",
                confidence=0.85,
            )
        ],
        cross_image_consistency="consistent",
        consistency_explanation="The vehicle appears consistent across images.",
    )

    session = SessionLocal()

    try:
        result = compare_vehicle_identity(
            session=session,
            policy_number="POL-2026-10001",
            assessment=assessment,
        )
    finally:
        session.close()

    assert result.policy_found is True
    assert result.registration_match == "inconclusive"
    assert result.manufacturer_match == "match"
    assert result.model_match == "match"
    assert any(
        "Registration number could not be conclusively verified."
        in flag
        for flag in result.verification_flags
    )


def test_unknown_policy_number():
    assessment = VehicleIdentityAssessment(
        image_observations=[
            VehicleImageObservation(
                image_reference="front.jpg",
                registration_number="WB12AB1234",
                registration_readability="clear",
                manufacturer="Maruti Suzuki",
                model="Swift",
                confidence=0.95,
            )
        ],
        cross_image_consistency="consistent",
        consistency_explanation="Vehicle appears consistent.",
    )

    session = SessionLocal()

    try:
        result = compare_vehicle_identity(
            session=session,
            policy_number="UNKNOWN-POLICY-999",
            assessment=assessment,
        )
    finally:
        session.close()

    assert result.policy_found is False
    assert result.registration_match == "inconclusive"
    assert result.manufacturer_match == "inconclusive"
    assert result.model_match == "inconclusive"
    assert "Policy number not found in database." in result.verification_flags