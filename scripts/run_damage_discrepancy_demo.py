from claimsphere_ai.graph.policy_graph import policy_graph


IMAGE_PATHS = [
    "data/sample_claims/multi_view/optimized/front.jpg",
    "data/sample_claims/multi_view/optimized/rear.jpg",
    "data/sample_claims/multi_view/optimized/left_side.jpg",
    "data/sample_claims/multi_view/optimized/right_side.jpg",
]


def main():

    print("\n===== CLAIMSPHERE AI - DAMAGE DISCREPANCY TEST =====")

    result = policy_graph.invoke({
        "claim_description": (
            "My car met with an accident on 15 June 2026. "
            "Only the front bumper and bonnet were damaged."
        ),
        "policy_number": "POL-2026-10001",
        "image_paths": IMAGE_PATHS,
    })

    damage = result.get("damage_result")

    if not damage:
        print("Damage assessment was not completed.")
        return

    print("\n===== CUSTOMER REPORTED DAMAGE =====")

    for component in damage.vehicle_components:
        if component.evidence_source in ["customer_report", "both"]:
            print("-", component.component)

    print("\n===== DEBUG - EVIDENCE SOURCES =====")

    for component in damage.vehicle_components:
        print(
            component.component,
            "->",
            component.evidence_source
        )


    print("\n===== PHOTOGRAPH OBSERVED DAMAGE =====")

    for component in damage.vehicle_components:
        if component.evidence_source in ["photograph", "both"]:
            print("-", component.component)

    print("\n===== DAMAGE DISCREPANCIES =====")

    if damage.discrepancies:
        for discrepancy in damage.discrepancies:
            print("-", discrepancy)
    else:
        print("No discrepancies identified.")

    print("\n===== ASSESSMENT LIMITATIONS =====")

    for limitation in damage.limitations:
        print("-", limitation)


if __name__ == "__main__":
    main()