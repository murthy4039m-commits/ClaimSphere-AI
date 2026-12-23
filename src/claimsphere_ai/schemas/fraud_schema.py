from typing import Literal
from pydantic import BaseModel, Field


class FraudIndicator(BaseModel):
    indicator_name: str = Field(
        description="Name of the potential fraud indicator."
    )

    category: Literal[
    "repair_bill",
    "policy_timing",
    "customer_identity",
    "vehicle_registration",
    "vehicle_identity",
    "damage_discrepancy",
    "accident_circumstances",
    "document_integrity"
    
]

    severity: Literal[
        "low",
        "medium",
        "high"
    ]

    description: str = Field(
        description="Explanation of the identified concern."
    )

    supporting_evidence: list[str] = Field(
        default_factory=list,
        description="Evidence supporting this indicator."
    )

    requires_human_review: bool = True



class FraudCheckDetail(BaseModel):
    check_name: str

    status: Literal[
        "flagged",
        "clear",
        "inconclusive"
    ]

    explanation: str

    supporting_evidence: list[str] = Field(
        default_factory=list
    )


class FraudAssessment(BaseModel):
    assessment_status: Literal[
        "completed",
        "incomplete"
    ]

    risk_level: Literal[
        "low",
        "medium",
        "high",
        "undetermined"
    ]

    fraud_indicators: list[FraudIndicator] = Field(
        default_factory=list
    )
    
    check_results: dict[str, Literal[
    "flagged",
    "clear",
    "inconclusive"]] = Field(default_factory=dict)

    
    check_details: list[FraudCheckDetail] = Field(
    default_factory=list
    )
    assessment_summary: str

    human_review_required: bool = True

    limitations: list[str] = Field(
        default_factory=list
    )


