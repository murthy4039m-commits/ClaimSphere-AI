from claimsphere_ai.agents.fraud_detection_agent import (
    run_fraud_detection,
)

from claimsphere_ai.schemas.vehicle_identity_schema import (
    VehicleDatabaseComparison,
)

from claimsphere_ai.schemas.damage_schema import (
    DamageAssessment,
)


def main():

    # Simulated vehicle comparison using our existing test case
    vehicle_comparison = VehicleDatabaseComparison(
        policy_found=True,
        policy_number="POL-2026-10001",
        registered_number="WB12AB1234",
        observed_registration_numbers=["AB-12-CDE"],
        registration_match="mismatch",
        registered_manufacturer="Maruti Suzuki",
        observed_manufacturers=["Honda"],
        manufacturer_match="mismatch",
        registered_model="Swift",
        observed_models=["Accord"],
        model_match="mismatch",
        verification_flags=[
            "Registration number mismatch",
            "Manufacturer mismatch",
            "Model mismatch",
        ],
        verification_summary=(
            "Observed vehicle differs from the registered policy vehicle."
        ),
    )

    # Simulated damage assessment using our existing test case
    damage_assessment = DamageAssessment(
        assessment_method="image",
        damage_summary=(
            "Photographs show damage to the bumper, bonnet, "
            "headlamp, fender and doors."
        ),
        discrepancies=[
            "Customer reported only bumper and bonnet damage, "
            "but photographs show additional damage."
        ],
        limitations=[
            "Hidden damage cannot be determined from photographs."
        ],
    )

    # Run Fraud Detection Agent
    result = run_fraud_detection(
        vehicle_comparison=vehicle_comparison,
        damage_assessment=damage_assessment,
    )

    print("\n===== CLAIMSPHERE FRAUD DETECTION =====")

    print("\nRisk Level:", result.risk_level)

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


if __name__ == "__main__":
    main()