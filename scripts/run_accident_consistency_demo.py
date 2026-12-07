
from datetime import date

from claimsphere_ai.agents.accident_consistency_agent import (
    assess_accident_consistency,
)
from claimsphere_ai.schemas.claim_schema import ClaimIntake
from claimsphere_ai.schemas.damage_schema import (
    DamageAssessment,
    DamageItem,
)


claim = ClaimIntake(
    accident_date=date(2026, 6, 15),
    claim_type="motor",
    vehicle_damage=["front bumper", "bonnet"],
    accident_description=(
        "The customer reports an accident on 15 June 2026. "
        "Only the front bumper and bonnet were reported damaged."
    ),
    missing_information=[],
)

damage = DamageAssessment(
    assessment_method="image",
    damage_summary=(
        "Photographs show damage to the front bumper, bonnet, "
        "left headlamp, front fender and left-side doors."
    ),
    vehicle_components=[
        DamageItem(
            component="Front Bumper",
            evidence_source="both",
            reported_condition="Damaged",
            observed_condition="Visible damage",
        ),
        DamageItem(
            component="Bonnet",
            evidence_source="both",
            reported_condition="Damaged",
            observed_condition="Visible damage",
        ),
        DamageItem(
            component="Left Front Headlamp",
            evidence_source="photograph",
            observed_condition="Visible damage",
        ),
        DamageItem(
            component="Front Left Fender",
            evidence_source="photograph",
            observed_condition="Visible damage",
        ),
    ],
    discrepancies=[
        "Photographs show additional damage not reported by the customer."
    ],
    assessment_basis="Synthetic customer statement and photo assessment.",
    limitations=["Hidden damage cannot be determined from photographs."],
)

result = assess_accident_consistency(
    claim_details=claim,
    damage_assessment=damage,
)

print("\n===== ACCIDENT CONSISTENCY ASSESSMENT =====")
print("Status:", result.assessment_status)
print("Check Result:", result.check_result)
print("\nSummary:")
print(result.assessment_summary)

print("\nInconsistencies:")
for item in result.inconsistencies:
    print("-", item.inconsistency)
    print("  Severity:", item.severity)
    print("  Evidence:", item.conflicting_evidence)

print("\nLimitations:")
for item in result.limitations:
    print("-", item)
