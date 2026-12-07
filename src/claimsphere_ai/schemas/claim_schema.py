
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




class ClaimSubmission(BaseModel):
    """Structured information submitted through the claim form."""

    customer_name: str = Field(min_length=2, description="Customer's full name.")

    policy_number: str = Field(min_length=1, description="Insurance policy number.")

    vehicle_registration: str = Field(
    min_length=4,
    description="Vehicle registration number provided by the customer.")

    accident_date: date = Field(description="Customer-reported accident date.")

    accident_location: str = Field(min_length=2, description="Location where the accident occurred.")

    claim_type: str = Field(min_length=2, description="Type of insurance claim.")

    accident_description: str = Field(min_length=10, description="Customer's description of the accident.")

    reported_damage: list[str] = Field(default_factory=list, description="Vehicle components reported as damaged.")
