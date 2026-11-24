
from datetime import date

from pydantic import BaseModel, Field


class ClaimIntake(BaseModel):
    """
    Structured information extracted from an
    insurance claim description.
    """

    accident_date: date | None = Field(
        default=None,
        description="Date when the accident occurred. "
                    "Use None if not provided."
    )

    claim_type: str = Field(
        description="Category of the insurance claim."
    )

    vehicle_damage: list[str] = Field(
        default_factory=list,
        description="Vehicle components reported as damaged."
    )

    accident_description: str = Field(
        description="Summary of the accident based "
                    "only on customer-provided information."
    )

    missing_information: list[str] = Field(
        default_factory=list,
        description="Important information required "
                    "to complete the claim intake."
    )
