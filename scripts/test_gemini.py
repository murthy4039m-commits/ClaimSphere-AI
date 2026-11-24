
import os
from dotenv import load_dotenv
from google import genai


# Primary model first, fallback model second
MODELS = [
    "gemini-3.1-flash-lite",
    "gemini-3.8-flash",
]


def test_gemini_connection():
    load_dotenv()

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY not found. Check your .env file."
        )

    prompt = """
    You are the AI engine of ClaimSphere AI.
    Introduce yourself and explain your role in two sentences.
    """

    print("Starting Gemini connection test...")

    with genai.Client(api_key=api_key) as client:

        for index, model in enumerate(MODELS):
            model_type = "PRIMARY" if index == 0 else "FALLBACK"

            print(f"\nTrying {model_type} model: {model}")

            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                )

                if not response.text:
                    raise RuntimeError("Gemini returned an empty response.")

                print("\n" + "=" * 50)
                print(f"SUCCESS: {model}")
                print("=" * 50)
                print(response.text)
                print("\nGemini connection successful!")

                return

            except Exception as error:
                print(f"\n{model} failed.")
                print(f"Reason: {error}")

                if index < len(MODELS) - 1:
                    print("Switching to fallback model...")

        print("\nAll Gemini models failed.")
        print("Please check API availability, quota and model access.")


if __name__ == "__main__":
    test_gemini_connection()
