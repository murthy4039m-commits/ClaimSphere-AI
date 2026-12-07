
from datetime import date

from claimsphere_ai.graph.policy_graph import policy_graph


def run_test(title, description, policy_number):
    print(f"\n===== {title} =====")

    result = policy_graph.invoke({
        "claim_description": description,
        "policy_number": policy_number,
    })

    print("Error:", result.get("error"))

    # Policy verification result
    policy = result.get("policy_result")

    if policy:
        print("Policy Found:", policy.policy_found)
        print("Policy Valid:", policy.policy_valid_on_accident_date)
    else:
        print("Policy Verification: Not completed")

    # Damage assessment result
    damage = result.get("damage_result")

    if damage:
        print("\n===== DAMAGE ASSESSMENT =====")
        print("Assessment Method:", damage.assessment_method)
        print("Damage Summary:", damage.damage_summary)

        for item in damage.vehicle_components:
            print("\nComponent:", item.component)
            print("Evidence:", item.evidence_source)
            print("Reported Condition:", item.reported_condition)
    else:
        print("\nDamage Assessment: Not completed")

            # Vehicle identity result
    identity = result.get("vehicle_identity_result")

    if identity:
        print("\n===== VEHICLE IDENTITY =====")
        print("Cross-image Consistency:", identity.cross_image_consistency)
    else:
        print("\n===== VEHICLE IDENTITY =====")
        print("Status: Skipped - No vehicle photographs supplied")

    comparison = result.get("vehicle_comparison_result")

    if comparison:
        print("Registration Match:", comparison.registration_match)
        print("Manufacturer Match:", comparison.manufacturer_match)
        print("Model Match:", comparison.model_match)

    # Accident circumstances result
    accident = result.get("accident_consistency_result")

    if accident:
        print("\n===== ACCIDENT CIRCUMSTANCES =====")
        print("Check Result:", accident.check_result)
        print("Summary:", accident.assessment_summary)

    # Document verification result
    document = result.get("document_verification_result")

    if document:
        print("\n===== DOCUMENT VERIFICATION =====")
        print("Check Result:", document.check_result)
    else:
        print("\n===== DOCUMENT VERIFICATION =====")
        print("Status: Skipped - No policy document supplied")

    # Final fraud detection result
    fraud = result.get("fraud_result")

    if fraud:
        print("\n===== FINAL FRAUD ASSESSMENT =====")
        print("Risk Level:", fraud.risk_level)
        print("Assessment Status:", fraud.assessment_status)
        print("Human Review Required:", fraud.human_review_required)

        for indicator in fraud.fraud_indicators:
            print("\nIndicator:", indicator.indicator_name)
            print("Severity:", indicator.severity)
            print("Description:", indicator.description)
            print("Evidence:", indicator.supporting_evidence)
# TEST 1: Valid policy and accident date
run_test(
    "TEST 1 - VALID POLICY",
    "My car met with an accident on 15 June 2026. "
    "The front bumper was damaged.",
    "POL-2026-10001",
)

# TEST 2: Unknown policy number
run_test(
    "TEST 2 - UNKNOWN POLICY",
    "My car met with an accident on 15 June 2026. "
    "The front bumper was damaged.",
    "POL-9999-99999",
)

# TEST 3: Missing accident date
run_test(
    "TEST 3 - MISSING ACCIDENT DATE",
    "My car met with an accident. The front bumper "
    "and bonnet were damaged.",
    "POL-2026-10001",
)
