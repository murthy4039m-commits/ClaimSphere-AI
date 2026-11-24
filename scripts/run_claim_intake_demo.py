
from claimsphere_ai.agents.claim_intake_agent import extract_claim


# Three synthetic insurance claim examples
test_claims = [
    """
    My car was involved in an accident on November 20, 2026.
    The front bumper and headlight were damaged.
    I need to file an insurance claim.
    """,

    """
    Yesterday, my vehicle was hit by another car
    while parked outside my office.
    The rear door and rear bumper were damaged.
    My vehicle registration is WB12AB1234.
    """,

    """
    I had an accident with my motorcycle last week.
    The front mudguard and headlight are damaged.
    I want to claim insurance for the repairs.
    """
]


def main():

    for index, description in enumerate(test_claims, start=1):

        print("\n" + "=" * 60)
        print(f"TEST CASE {index}")
        print("=" * 60)

        try:
            result = extract_claim(description)

            print("\nSTRUCTURED CLAIM OUTPUT:\n")

            print(result.model_dump_json(indent=4))

            print("\nVALIDATION: SUCCESS")

        except Exception as error:
            print("\nVALIDATION: FAILED")
            print(f"Error: {type(error).__name__}: {error}")


if __name__ == "__main__":
    main()
