
from datetime import date

from claimsphere_ai.graph.policy_graph import policy_graph


def run_test(title, description, policy_number):
    print(f"\n===== {title} =====")

    result = policy_graph.invoke({
        "claim_description": description,
        "policy_number": policy_number,
    })

    print("Error:", result.get("error"))

    policy = result.get("policy_result")

    if policy:
        print("Policy Found:", policy.policy_found)
        print("Policy Valid:", policy.policy_valid_on_accident_date)
    else:
        print("Policy Verification: Not completed")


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
