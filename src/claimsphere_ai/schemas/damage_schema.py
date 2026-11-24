
from typing import Literal

from pydantic import BaseModel, Field



class DamageItem(BaseModel):
    component: str = Field(
        description="Name of the vehicle component."
    )

    evidence_source: Literal[
        "customer_report",
        "photograph",
        "both"
    ] = Field(
        description="Where the damage information came from."
    )

    reported_condition: str | None = Field(
        default=None,
        description="Damage condition described by the customer."
    )

    observed_condition: str | None = Field(
        default=None,
        description="Damage visibly observed in the photograph."
    )

    supporting_images: list[str] = Field(
        default_factory=list,
        description=(
            "Exact photograph references supporting this component's "
            "visual damage observation. Use the image labels supplied "
            "to the model. Empty when no photograph supports the finding."
        )
    )

    confidence: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Model-generated confidence estimate, not a calibrated probability."
    )

    requires_visual_inspection: bool = Field(
        default=True,
        description="Whether further visual or physical inspection is required."
    )



class DamageAssessment(BaseModel):
    assessment_method: Literal[
        "text",
        "image",
        "combined"
    ] = Field(
        description="Method used for this damage assessment."
    )

    damage_summary: str = Field(
        description="Summary of reported and/or visually observed damage."
    )

    vehicle_components: list[DamageItem] = Field(
        default_factory=list,
        description="Vehicle components identified during assessment."
    )

    discrepancies: list[str] = Field(
        default_factory=list,
        description="Differences between customer reports and visual evidence."
    )

    assessment_basis: str = Field(
        default="",
        description="Evidence used as the basis for this assessment."
    )

    limitations: list[str] = Field(
        default_factory=list,
        description="Uncertainties and additional inspection requirements."
    )
