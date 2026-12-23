from typing import Literal

from pydantic import BaseModel, Field


class RepairItemVerification(BaseModel):
    repair_description: str

    verification_status: Literal[
        "supported",
        "partially_supported",
        "unsupported",
        "requires_review",
    ]

    matching_vehicle_component: str | None = None
    explanation: str


class RepairBillVerification(BaseModel):
    verification_status: Literal[
        "consistent",
        "inconsistent",
        "requires_review",
    ]

    verified_items: list[RepairItemVerification] = Field(
        default_factory=list
    )

    total_bill_amount: float | None = None

    cost_assessment: str = Field(
        description=(
            "Explain whether costs can be assessed from available "
            "evidence. Do not invent market prices."
        )
    )

    limitations: list[str] = Field(default_factory=list)

    human_review_required: bool = True