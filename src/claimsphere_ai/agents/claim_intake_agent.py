
from langchain_core.prompts import ChatPromptTemplate

from claimsphere_ai.schemas.claim_schema import ClaimIntake
from claimsphere_ai.services.llm_service import get_structured_llm


# Step 1: Define the agent's instructions
SYSTEM_PROMPT = """
You are the Claim Intake Agent for ClaimSphere AI,
an intelligent insurance claims investigation platform.

Your responsibility is to extract structured information
from customer-provided insurance claim descriptions.

Follow these rules:

1. Extract only information supported by the customer's input.
2. Never invent dates, vehicle details or accident information.
3. If the accident date is unavailable or ambiguous,
   return null.
4. Identify the type of insurance claim.
5. List all vehicle components reported as damaged.
6. Provide a concise accident description.
7. Identify important missing information, such as:
   - Policy number
   - Vehicle registration number
   - Accident location
   - Customer information
8. Do not assume that missing information is verified.
9. Do not make insurance approval or rejection decisions.

10. If accident_date is null, you MUST include
    "Exact accident date" in missing_information.

11. If the customer uses relative dates such as
    "yesterday", "last week", or "a few days ago",
    do not guess the actual calendar date.
    Return null for accident_date and include
    "Exact accident date" in missing_information.

12. If the accident date is explicitly provided
    as a complete and unambiguous date, extract it
    and do not include it in missing_information.

Return the information using the provided structured schema.
"""


# Step 2: Create the prompt template
claim_intake_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", SYSTEM_PROMPT),
        (
            "human",
            "Extract the insurance claim information "
            "from the following description:\n\n"
            "{claim_description}"
        ),
    ]
)


# Step 3: Create the extraction function
def extract_claim(claim_description: str) -> ClaimIntake:
    """
    Extract structured insurance claim information
    from a customer's natural language description.
    """

    if not claim_description.strip():
        raise ValueError("Claim description cannot be empty.")

    structured_llm = get_structured_llm(ClaimIntake)

    claim_chain = claim_intake_prompt | structured_llm

    result = claim_chain.invoke(
        {
            "claim_description": claim_description
        }
    )

    # Deterministic completeness validation
    if result.accident_date is None:
        if "Exact accident date" not in result.missing_information:
            result.missing_information.append(
                "Exact accident date"
            )

    return result
