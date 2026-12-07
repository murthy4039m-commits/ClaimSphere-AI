
from pydantic import BaseModel, Field


class ExtractedClaimDocument(BaseModel):
    document_type: str = Field(
        description=(
            "Document category: driving_licence, "
            "masked_identity_document, insurance_policy, "
            "fir_police_report, or unknown."
        )
    )

    # Common claim and identity information
    customer_name: str | None = None
    policy_number: str | None = None
    vehicle_registration: str | None = None

    # Insurance policy information
    insurer_name: str | None = None
    policy_start_date: str | None = None
    policy_end_date: str | None = None
    claim_type: str | None = None
    coverages: list[str] = Field(default_factory=list)
    exclusions: list[str] = Field(default_factory=list)

    # Driving licence information
    licence_valid_from: str | None = None
    licence_valid_until: str | None = None
    licence_classes: list[str] = Field(default_factory=list)
    issuing_authority: str | None = None

    # FIR / police report information
    fir_reference: str | None = None
    police_station: str | None = None
    report_date: str | None = None
    accident_date: str | None = None
    accident_time: str | None = None
    accident_location: str | None = None

    # Damage information
    reported_damage: list[str] = Field(default_factory=list)

    # Extraction transparency
    missing_fields: list[str] = Field(default_factory=list)
