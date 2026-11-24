
from claimsphere_ai.services.llm_service import get_llm


def main():

    print("Initializing ClaimSphere AI LLM Service...")

    try:
        llm = get_llm()

        response = llm.invoke(
            "Explain the purpose of ClaimSphere AI in two sentences."
        )

        print("\nGemini response:")
        print(response.text)

        print("\nLLM service working successfully!")

    except Exception as error:
        print("\nLLM service failed.")
        print(error)


if __name__ == "__main__":
    main()
