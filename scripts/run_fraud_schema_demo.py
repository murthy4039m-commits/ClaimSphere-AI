from claimsphere_ai.schemas.fraud_schema import (
    FraudIndicator,
    FraudAssessment,
)


def main():

    indicator = FraudIndicator(
        indicator_name="Vehicle identity mismatch",
        category="vehicle_identity",
        severity="high",
        description=(
            "The vehicle registration and model observed "
            "in photographs differ from the policy records."
        ),
        supporting_evidence=[
            "Registered vehicle: Maruti Suzuki Swift",
            "Observed vehicle: Honda Accord",
            "Registration number mismatch",
        ],
    )

    assessment = FraudAssessment(
        assessment_status="completed",
        risk_level="high",
        fraud_indicators=[indicator],
        assessment_summary=(
            "Vehicle identity discrepancies require manual review."
        ),
        human_review_required=True,
        limitations=[
            "A mismatch does not establish fraudulent intent.",
            "Human verification is required."
        ],
    )

    print("\n===== FRAUD DETECTION SCHEMA TEST =====")
    print(assessment.model_dump_json(indent=4))


if __name__ == "__main__":
    main()