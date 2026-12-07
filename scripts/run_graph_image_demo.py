from claimsphere_ai.graph.policy_graph import policy_graph


IMAGE_PATHS = [
    "data/sample_claims/multi_view/optimized/front.jpg",
    "data/sample_claims/multi_view/optimized/rear.jpg",
    "data/sample_claims/multi_view/optimized/left_side.jpg",
    "data/sample_claims/multi_view/optimized/right_side.jpg",
]


def main():
    print("\n===== CLAIMSPHERE AI - IMAGE GRAPH DEMO =====")

    result = policy_graph.invoke({
        "claim_description": (
            "My car met with an accident on 15 June 2026. "
            "The front bumper and bonnet were damaged."
        ),
        "policy_number": "POL-2026-10001",
        "image_paths": IMAGE_PATHS,
    })

    print("\n===== POLICY VERIFICATION =====")

    policy = result.get("policy_result")

    if policy:
        print("Policy Found:", policy.policy_found)
        print("Policy Valid:", policy.policy_valid_on_accident_date)

    print("\n===== DAMAGE ASSESSMENT =====")

    damage = result.get("damage_result")

    if damage:
        print("Assessment Method:", damage.assessment_method)
        print("Damage Summary:", damage.damage_summary)

        for item in damage.vehicle_components:
            print("\nComponent:", item.component)
            print("Evidence Source:", item.evidence_source)
            print("Observed Condition:", item.observed_condition)
            print("Supporting Images:", item.supporting_images)
    else:
        print("Damage assessment was not completed.")

    if result.get("error"):
        print("\nInvestigation Error:", result["error"])


if __name__ == "__main__":
    main()