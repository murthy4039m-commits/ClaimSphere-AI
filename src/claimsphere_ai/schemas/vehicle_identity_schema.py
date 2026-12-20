
from typing import Literal

from pydantic import BaseModel, Field


class VehicleImageObservation(BaseModel):
    image_reference: str = Field(
        description="Exact photograph reference supplied to the vision model."
    )

    registration_number: str | None = Field(
        default=None,
        description="Registration number visibly readable in the photograph. "
                    "Use None if it cannot be read reliably."
    )

    registration_readability: Literal[
        "clear",
        "partially_visible",
        "unreadable",
        "not_visible"
    ] = Field(
        description="How clearly the registration plate can be read."
    )

    manufacturer: str | None = Field(
        default=None,
        description="Visually identifiable vehicle manufacturer."
    )

    model: str | None = Field(
        default=None,
        description="Visually identifiable vehicle model."
    )

    colour: str | None = Field(
        default=None,
        description="Observed exterior vehicle colour."
    )

    body_style: str | None = Field(
        default=None,
        description="Observed body style, such as hatchback or sedan."
    )

    distinctive_features: list[str] = Field(
        default_factory=list,
        description="Visible features useful for comparing photographs."
    )

    confidence: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Model-generated confidence estimate, not a calibrated probability."
    )


class VehicleIdentityAssessment(BaseModel):
    assessment_status: Literal[
        "completed",
        "not_performed",
    ] = Field(
        default="not_performed",
        description="Whether image-based vehicle identity assessment was performed.",
    )
    image_observations: list[VehicleImageObservation] = Field(
        default_factory=list,
        description="Vehicle identity observations for each submitted photograph."
    )

    cross_image_consistency: Literal[
        "consistent",
        "possible_mismatch",
        "inconclusive"
    ] = Field(
        description="Whether the photographs appear to show the same vehicle."
    )

    consistency_explanation: str = Field(
        description="Evidence supporting the cross-image consistency assessment."
    )

    discrepancies: list[str] = Field(
        default_factory=list,
        description="Observable differences requiring further verification."
    )

    limitations: list[str] = Field(
        default_factory=list,
        description="Uncertainties and limitations of the image-based assessment."
    )


class VehicleDatabaseComparison(BaseModel):
    policy_found: bool

    policy_number: str

    registered_number: str | None = None

    observed_registration_numbers: list[str] = Field(
        default_factory=list
    )

    registration_match: Literal[
        "match",
        "mismatch",
        "inconclusive"
    ]

    registered_manufacturer: str | None = None

    observed_manufacturers: list[str] = Field(
        default_factory=list
    )

    manufacturer_match: Literal[
        "match",
        "mismatch",
        "inconclusive"
    ]

    registered_model: str | None = None

    observed_models: list[str] = Field(
        default_factory=list
    )

    model_match: Literal[
        "match",
        "mismatch",
        "inconclusive"
    ]

    verification_flags: list[str] = Field(
        default_factory=list,
        description="Evidence-based identity verification flags."
    )

    verification_summary: str


