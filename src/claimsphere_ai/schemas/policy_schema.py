
from datetime import date
from decimal import Decimal

from pydantic import BaseModel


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
    vehicle_registration: str | None = None

    policy_type: str | None = None
    insurer_name: str | None = None

    start_date: date | None = None
    end_date: date | None = None
    accident_date: date

    policy_valid_on_accident_date: bool

    sum_insured: Decimal | None = None

    coverages: list[CoverageDetail] = []
    exclusions: list[ExclusionDetail] = []

    verification_message: str


