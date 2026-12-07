
from sqlalchemy import select
from sqlalchemy.orm import Session

from claimsphere_ai.database.models import Policy
from claimsphere_ai.schemas.vehicle_identity_schema import (
    VehicleIdentityAssessment,
    VehicleDatabaseComparison,
)


def compare_vehicle_identity(
    session: Session,
    policy_number: str,
    assessment: VehicleIdentityAssessment,
) -> VehicleDatabaseComparison:
    """Compare image-based vehicle observations with policy records."""

    statement = (
        select(Policy)
        .where(Policy.policy_number == policy_number)
    )

    policy = session.scalar(statement)

    if policy is None:
        return VehicleDatabaseComparison(
            policy_found=False,
            policy_number=policy_number,
            registration_match="inconclusive",
            manufacturer_match="inconclusive",
            model_match="inconclusive",
            verification_flags=["Policy number not found in database."],
            verification_summary=(
                "Vehicle identity could not be verified because "
                "the supplied policy number was not found."
            ),
        )

    vehicle = policy.vehicle

    registered_number = (
        vehicle.registration_number.strip().upper()
    )

    registered_manufacturer = (
        vehicle.manufacturer.strip().upper()
        if vehicle.manufacturer else None
    )

    registered_model = (
        vehicle.model.strip().upper()
        if vehicle.model else None
    )

    observed_numbers = list(dict.fromkeys(
        observation.registration_number.strip().upper()
        for observation in assessment.image_observations
        if observation.registration_number
        and observation.registration_readability == "clear"
    ))

    observed_manufacturers = list(dict.fromkeys(
        observation.manufacturer.strip().upper()
        for observation in assessment.image_observations
        if observation.manufacturer
    ))

    observed_models = list(dict.fromkeys(
        observation.model.strip().upper()
        for observation in assessment.image_observations
        if observation.model
    ))

    # Registration comparison
    if not observed_numbers:
        registration_match = "inconclusive"
    elif all(number == registered_number for number in observed_numbers):
        registration_match = "match"
    else:
        registration_match = "mismatch"

    # Manufacturer comparison
    if not observed_manufacturers or not registered_manufacturer:
        manufacturer_match = "inconclusive"
    elif all(
        manufacturer == registered_manufacturer
        for manufacturer in observed_manufacturers
    ):
        manufacturer_match = "match"
    else:
        manufacturer_match = "mismatch"

    # Model comparison
    if not observed_models or not registered_model:
        model_match = "inconclusive"
    elif all(
        model == registered_model
        for model in observed_models
    ):
        model_match = "match"
    else:
        model_match = "mismatch"

    flags = []

    if registration_match == "mismatch":
        flags.append(
            "Registration number observed in photographs "
            "does not match the policy vehicle."
        )

    if manufacturer_match == "mismatch":
        flags.append(
            "Observed vehicle manufacturer differs from "
            "the registered vehicle manufacturer."
        )

    if model_match == "mismatch":
        flags.append(
            "Observed vehicle model differs from "
            "the registered vehicle model."
        )

    if registration_match == "inconclusive":
        flags.append(
            "Registration number could not be conclusively verified."
        )

    if assessment.cross_image_consistency == "possible_mismatch":
        flags.append(
            "Photographs contain possible cross-image vehicle inconsistencies."
        )

    if assessment.cross_image_consistency == "inconclusive":
        flags.append(
            "Cross-image vehicle consistency could not be established."
        )

    if flags:
        summary = (
            "Vehicle identity verification identified one or more "
            "items requiring manual review."
        )
    else:
        summary = (
            "Available vehicle identity observations are consistent "
            "with the registered policy vehicle."
        )

    return VehicleDatabaseComparison(
        policy_found=True,
        policy_number=policy_number,
        registered_number=vehicle.registration_number,
        observed_registration_numbers=observed_numbers,
        registration_match=registration_match,
        registered_manufacturer=vehicle.manufacturer,
        observed_manufacturers=observed_manufacturers,
        manufacturer_match=manufacturer_match,
        registered_model=vehicle.model,
        observed_models=observed_models,
        model_match=model_match,
        verification_flags=flags,
        verification_summary=summary,
    )
