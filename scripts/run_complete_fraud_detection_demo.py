
from datetime import date

from claimsphere_ai.agents.fraud_detection_agent import (
    run_fraud_detection,
)
from claimsphere_ai.schemas.policy_schema import (
    PolicyVerificationResult,
)
from claimsphere_ai.schemas.vehicle_identity_schema import (
    VehicleDatabaseComparison,
)
from claimsphere_ai.schemas.damage_schema import DamageAssessment
from claimsphere_ai.schemas.investigation_schema import (
    AccidentConsistencyAssessment,
    AccidentInconsistency,
    DocumentVerificationAssessment,
    DocumentFinding,
)


# 1. Policy timing result
policy_result = PolicyVerificationResult(
    policy_found=True,
    policy_number="POL-2026-10001",
    accident_date=date(2026, 6, 15),
    policy_valid_on_accident_date=True,
    verification_message="Accident date falls within the policy period.",
)


# 2. Vehicle identity result
vehicle_comparison = VehicleDatabaseComparison(
    policy_found=True,
    policy_number="POL-2026-10001",
    registered_number="WB12AB1234",
    observed_registration_numbers=["WB12XX9999"],
    registration_match="mismatch",
    registered_manufacturer="Maruti Suzuki",
    observed_manufacturers=["Honda"],
    manufacturer_match="mismatch",
    registered_model="Swift",
    observed_models=["Accord"],
    model_match="mismatch",
    verification_flags=["Vehicle identity mismatch"],
    verification_summary="Observed vehicle details differ from policy records.",
)


# 3. Damage discrepancy result
damage_assessment = DamageAssessment(
    assessment_method="image",
    damage_summary="Photographs show additional vehicle damage.",
    discrepancies=[
        "Customer reported bumper and bonnet damage, "
        "but photographs show additional left-side damage."
    ],
    assessment_basis="Synthetic image assessment.",
    limitations=["Hidden damage cannot be determined from photographs."],
)


# 4. Accident circumstances result
accident_consistency = AccidentConsistencyAssessment(
    assessment_status="completed",
    check_result="flagged",
    inconsistencies=[
        AccidentInconsistency(
            inconsistency="Reported damage does not cover all photographed damage.",
            customer_statement="Customer reported bumper and bonnet damage.",
            conflicting_evidence="Photographs show additional left-side damage.",
            severity="medium",
        )
    ],
    assessment_summary="The reported damage scope differs from photographic evidence.",
    supporting_evidence=[
        "Photographs show additional left-side damage."
    ],
    limitations=["Independent accident evidence is unavailable."],
)


# 5. Document verification result
document_verification = DocumentVerificationAssessment(
    assessment_status="completed",
    check_result="flagged",
    document_type="insurance_policy",
    extracted_fields={
        "policy_number": "POL-2026-10001",
        "vehicle_registration": "WB12XX9999",
    },
    findings=[
        DocumentFinding(
            field_name="policy_number",
            extracted_value="POL-2026-10001",
            database_value="POL-2026-10001",
            finding_status="match",
            explanation="Policy number matches.",
        ),
        DocumentFinding(
            field_name="vehicle_registration",
            extracted_value="WB12XX9999",
            database_value="WB12AB1234",
            finding_status="mismatch",
            explanation="Vehicle registration differs.",
        ),
    ],
    assessment_summary="The document vehicle registration differs from database records.",
    limitations=[
        "Document authenticity has not been established."
    ],
)


# Run all five fraud investigation checks
result = run_fraud_detection(
    policy_result=policy_result,
    vehicle_comparison=vehicle_comparison,
    damage_assessment=damage_assessment,
    accident_consistency=accident_consistency,
    document_verification=document_verification,
)


# Display the final report
print("\n===== CLAIMSPHERE COMPLETE FRAUD DETECTION =====")

print("\nRISK LEVEL:", result.risk_level)

print("\n===== CHECK RESULTS =====")
for check, status in result.check_results.items():
    print(f"{check}: {status}")

print("\n===== FRAUD INDICATORS =====")
for indicator in result.fraud_indicators:
    print("\nIndicator:", indicator.indicator_name)
    print("Category:", indicator.category)
    print("Severity:", indicator.severity)
    print("Description:", indicator.description)

    print("Supporting Evidence:")
    for evidence in indicator.supporting_evidence:
        print("-", evidence)

print("\n===== SUMMARY =====")
print(result.assessment_summary)

print("\nHuman Review Required:", result.human_review_required)

print("\n===== LIMITATIONS =====")
for limitation in result.limitations:
    print("-", limitation)
