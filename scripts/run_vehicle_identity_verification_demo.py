
from claimsphere_ai.agents.vehicle_identity_agent import (
    assess_vehicle_identity,
)
from claimsphere_ai.database.connection import SessionLocal
from claimsphere_ai.services.vehicle_identity_service import (
    compare_vehicle_identity,
)


IMAGE_PATHS = [
    "data/sample_claims/multi_view/optimized/front.jpg",
    "data/sample_claims/multi_view/optimized/rear.jpg",
    "data/sample_claims/multi_view/optimized/left_side.jpg",
    "data/sample_claims/multi_view/optimized/right_side.jpg",
]
POLICY_NUMBER = "POL-2026-10001"


def main():
    print("\n===== VEHICLE IDENTITY VERIFICATION =====")

    # Stage 1: Analyse photographs
    print("\nStage 1: Analysing vehicle photographs...")

    assessment = assess_vehicle_identity(IMAGE_PATHS)

    print("Cross-image consistency:", assessment.cross_image_consistency)

    # Stage 2: Compare with PostgreSQL
    print("\nStage 2: Comparing with policy database...")

    session = SessionLocal()

    try:
        result = compare_vehicle_identity(
            session=session,
            policy_number=POLICY_NUMBER,
            assessment=assessment,
        )
    finally:
        session.close()

    # Stage 3: Display comparison
    print("\n===== DATABASE COMPARISON RESULT =====")

    print("Policy Found:", result.policy_found)
    print("Policy Number:", result.policy_number)

    print("\nREGISTRATION:")
    print("Registered:", result.registered_number)
    print("Observed:", result.observed_registration_numbers)
    print("Match:", result.registration_match)

    print("\nMANUFACTURER:")
    print("Registered:", result.registered_manufacturer)
    print("Observed:", result.observed_manufacturers)
    print("Match:", result.manufacturer_match)

    print("\nMODEL:")
    print("Registered:", result.registered_model)
    print("Observed:", result.observed_models)
    print("Match:", result.model_match)

    print("\nVERIFICATION FLAGS:")
    for flag in result.verification_flags:
        print("-", flag)

    print("\nSUMMARY:")
    print(result.verification_summary)


if __name__ == "__main__":
    main()
