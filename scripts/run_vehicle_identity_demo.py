
from claimsphere_ai.agents.vehicle_identity_agent import (
    assess_vehicle_identity,
)


IMAGE_PATHS = [
    "data/sample_claims/multi_view/front.png",
    "data/sample_claims/multi_view/rear.png",
    "data/sample_claims/multi_view/left_side.png",
    "data/sample_claims/multi_view/right_side.png",
]


def main():
    result = assess_vehicle_identity(IMAGE_PATHS)

    print("\n===== CLAIMSPHERE VEHICLE IDENTITY ASSESSMENT =====")

    print("\nCROSS-IMAGE CONSISTENCY:")
    print(result.cross_image_consistency)

    print("\nEXPLANATION:")
    print(result.consistency_explanation)

    print("\nIMAGE OBSERVATIONS:")

    for observation in result.image_observations:
        print(f"\nImage: {observation.image_reference}")
        print(f"Registration: {observation.registration_number}")
        print(f"Readability: {observation.registration_readability}")
        print(f"Manufacturer: {observation.manufacturer}")
        print(f"Model: {observation.model}")
        print(f"Colour: {observation.colour}")
        print(f"Body Style: {observation.body_style}")
        print(f"Confidence: {observation.confidence}")
        print(f"Distinctive Features: {observation.distinctive_features}")

    print("\nDISCREPANCIES:")
    for item in result.discrepancies:
        print(f"- {item}")

    print("\nLIMITATIONS:")
    for item in result.limitations:
        print(f"- {item}")


if __name__ == "__main__":
    main()
