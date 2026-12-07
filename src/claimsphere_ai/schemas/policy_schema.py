
from datetime import date
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, Field


class CoverageDetail(BaseModel):
    coverage_name: str
    coverage_limit: Decimal
    deductible: Decimal


class ExclusionDetail(BaseModel):
    exclusion_name: str
    description: str | None = None


class PolicyVerificationResult(BaseModel):
    policy_found: bool
    policy_number: str | None = None
    customer_name: str | None = None
    submitted_customer_name: str | None = None
    customer_identity_status: Literal["match", "mismatch", "not_checked"] = "not_checked"
    submitted_vehicle_registration: str | None = None
    vehicle_registration_status: Literal["match", "mismatch", "not_checked"] = "not_checked"
    vehicle_registration: str | None = None
    policy_type: str | None = None
    insurer_name: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    accident_date: date
    policy_valid_on_accident_date: bool
    sum_insured: Decimal | None = None
    coverages: list[CoverageDetail] = Field(default_factory=list)
    exclusions: list[ExclusionDetail] = Field(default_factory=list)
    verification_message: str


class PolicyClauseReference(BaseModel):
    source: str
    page: int | float
    content: str


class PolicyRAGResult(BaseModel):
    query: str
    retrieved_clauses: list[PolicyClauseReference] = Field(default_factory=list)
    status: Literal["found", "not_found"] = "not_found"


class PolicyClauseFinding(BaseModel):
    finding: str
    source: str
    page: int | float
    supporting_clause: str


class PolicyCoverageAnalysisResult(BaseModel):
    coverage_status: Literal[
        "potentially_applicable",
        "potential_exclusion",
        "unclear"
    ] = "unclear"

    analysis_summary: str

    applicable_coverages: list[str] = Field(default_factory=list)
    potential_exclusions: list[str] = Field(default_factory=list)
    conditions_and_limitations: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)

    supporting_findings: list[PolicyClauseFinding] = Field(default_factory=list)