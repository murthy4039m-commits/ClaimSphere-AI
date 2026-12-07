from typing import Literal
from pydantic import BaseModel, Field

from datetime import date, time

class IndependentAccidentEvidence(BaseModel):
    evidence_type: Literal["police_report", "witness_statement", "hospital_record", "incident_report", "other"]
    source_reference: str | None = None
    evidence_text: str
    event_date: date | None = None
    event_time: time | None = None
    location: str | None = None
    vehicle_registration_numbers: list[str] = Field(default_factory=list)
    source_status: Literal["provided_unverified"] = "provided_unverified"


class AccidentEvidenceExtraction(BaseModel):
    document_type: str
    report_reference: str | None = None
    accident_date: date | None = None
    accident_time: time | None = None
    accident_location: str | None = None
    vehicle_registration_numbers: list[str] = Field(default_factory=list)
    incident_description: str | None = None
    persons_involved: list[str] = Field(default_factory=list)
    missing_fields: list[str] = Field(default_factory=list)
    extraction_limitations: list[str] = Field(default_factory=list)


class AccidentInconsistency(BaseModel):
    inconsistency: str

    customer_statement: str

    conflicting_evidence: str

    severity: Literal["low", "medium", "high"]


class AccidentConsistencyAssessment(BaseModel):
    assessment_status: Literal[
        "completed",
        "incomplete"
    ]

    check_result: Literal[
        "flagged",
        "clear",
        "inconclusive"
    ]

    inconsistencies: list[AccidentInconsistency] = Field(
        default_factory=list
    )

    assessment_summary: str

    supporting_evidence: list[str] = Field(
        default_factory=list
    )

    limitations: list[str] = Field(
        default_factory=list
    )


class DocumentFinding(BaseModel):
    field_name: str

    extracted_value: str | None = None

    database_value: str | None = None

    finding_status: Literal[
        "match",
        "mismatch",
        "unverifiable"
    ]

    explanation: str


class DocumentVerificationAssessment(BaseModel):
    assessment_status: Literal[
        "completed",
        "incomplete"
    ]

    check_result: Literal[
        "flagged",
        "clear",
        "inconclusive"
    ]

    document_type: str

    extracted_fields: dict[str, str] = Field(
        default_factory=dict
    )

    findings: list[DocumentFinding] = Field(
        default_factory=list
    )

    assessment_summary: str

    limitations: list[str] = Field(
        default_factory=list
    )