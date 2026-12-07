
import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_google_genai.chat_models import ( GoogleRateLimitError,GoogleAPIError,
)


load_dotenv()

PRIMARY_MODEL = "gemini-3.1-flash-lite"
FALLBACK_MODEL = "gemini-3.5-flash-lite"


def get_llm():
    """
    Returns a Gemini LLM with automatic fallback support.
    """

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise ValueError("GOOGLE_API_KEY not found in .env")

    primary_llm = ChatGoogleGenerativeAI(
        model=PRIMARY_MODEL,
        google_api_key=api_key,
        temperature=0,
    )

    fallback_llm = ChatGoogleGenerativeAI(
        model=FALLBACK_MODEL,
        google_api_key=api_key,
        temperature=0,
    )

    return primary_llm.with_fallbacks([fallback_llm])



def get_structured_llm(schema):
    """
    Returns a Gemini model that produces
    validated structured output with fallback support.
    """

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise ValueError("GOOGLE_API_KEY not found in .env")

    primary_llm = ChatGoogleGenerativeAI(
        model=PRIMARY_MODEL,
        google_api_key=api_key,
        temperature=0,
    )

    fallback_llm = ChatGoogleGenerativeAI(
        model=FALLBACK_MODEL,
        google_api_key=api_key,
        temperature=0,
    )

    primary_structured = primary_llm.with_structured_output(
        schema,
        method="json_schema",
    )

    fallback_structured = fallback_llm.with_structured_output(
        schema,
        method="json_schema",
    )

    return primary_structured.with_fallbacks(
        [fallback_structured]
    )




def get_vision_structured_llm(schema):
    """
    Returns a vision-capable Gemini model with
    automatic multi-model structured-output fallback.
    """

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise ValueError("GOOGLE_API_KEY not found in .env")

    # Primary vision model
    primary_vision_llm = ChatGoogleGenerativeAI(
        model="gemini-3.8-flash",
        google_api_key=api_key,
    )

    # First fallback
    fallback_vision_llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=api_key,
    )

    # Second fallback
    second_fallback_vision_llm = ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite",
        google_api_key=api_key,
    )

    primary_structured = primary_vision_llm.with_structured_output(
        schema,
        method="json_schema",
    )

    fallback_structured = fallback_vision_llm.with_structured_output(
        schema,
        method="json_schema",
    )

    second_fallback_structured = (
        second_fallback_vision_llm.with_structured_output(
            schema,
            method="json_schema",
        )
    )

    return primary_structured.with_fallbacks(
        [
            fallback_structured,
            second_fallback_structured,
        ],
        exceptions_to_handle=(GoogleRateLimitError, GoogleAPIError),
    )


