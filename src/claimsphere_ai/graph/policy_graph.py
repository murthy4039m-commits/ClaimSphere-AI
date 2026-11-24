
from datetime import date
from typing import NotRequired, TypedDict
from langgraph.graph import StateGraph, START, END
from claimsphere_ai.schemas.policy_schema import PolicyVerificationResult

from claimsphere_ai.schemas.claim_schema import ClaimIntake
from claimsphere_ai.schemas.policy_schema import PolicyVerificationResult
from claimsphere_ai.agents.claim_intake_agent import extract_claim

class PolicyGraphState(TypedDict):
    # Initial user inputs
    claim_description: str
    policy_number: str

    # Claim Intake Agent output
    claim_details: NotRequired[ClaimIntake]

    # Policy Verification Agent input
    accident_date: NotRequired[date]

    # Policy Verification Agent output
    policy_result: NotRequired[PolicyVerificationResult]

    error: NotRequired[str]


from claimsphere_ai.agents.policy_verification_agent import (
    run_policy_verification,
)



def claim_intake_node(state: PolicyGraphState):
    """Extract structured claim details from the user's description."""

    claim_details = extract_claim(
        state["claim_description"]
    )

    updates = {
        "claim_details": claim_details
    }

    if claim_details.accident_date is not None:
        updates["accident_date"] = claim_details.accident_date

    return updates



def route_after_claim_intake(state: PolicyGraphState):
    """Decide whether policy verification can proceed."""

    policy_number = state.get("policy_number", "").strip()
    accident_date = state.get("accident_date")

    if not policy_number:
        return "stop"

    if accident_date is None:
        return "stop"

    return "verify"



def route_after_policy_verification(state: PolicyGraphState):
    """Stop if the policy number was not found."""

    result = state.get("policy_result")

    if result is None or not result.policy_found:
        return "stop"

    return "continue"




def stop_investigation_node(state: PolicyGraphState):
    """Stop investigation and explain why."""

    if not state.get("policy_number", "").strip():
        message = "Policy number is missing. Investigation stopped."

    elif state.get("accident_date") is None:
        message = "Accident date is missing. Investigation stopped."

    elif (
        state.get("policy_result") is None
        or not state["policy_result"].policy_found
    ):
        message = "Policy number not found in database. Investigation stopped."

    else:
        message = "Investigation stopped."

    return {
        "error": message,
        "policy_result": None,
    }




def policy_verification_node(state: PolicyGraphState):
    """Verify the policy using the extracted accident date."""

    if "accident_date" not in state:
        return {
            "policy_result": None,
            "error": "Accident date is missing. Policy verification cannot proceed."
        }

    result = run_policy_verification(
        policy_number=state["policy_number"],
        accident_date=state["accident_date"],
    )

    return {
        "policy_result": result
    }




# Create the graph
builder = StateGraph(PolicyGraphState)

# Register nodes
builder.add_node("claim_intake", claim_intake_node)
builder.add_node("policy_verification", policy_verification_node)
builder.add_node("stop_investigation", stop_investigation_node)

# Starting point
builder.add_edge(START, "claim_intake")

# Conditional routing after claim intake
builder.add_conditional_edges(
    "claim_intake",
    route_after_claim_intake,
    {
        "verify": "policy_verification",
        "stop": "stop_investigation",
    },
)


# Route after policy verification
builder.add_conditional_edges(
    "policy_verification",
    route_after_policy_verification,
    {
        "continue": END,
        "stop": "stop_investigation",
    },
)

# Stop node ends the workflow
builder.add_edge("stop_investigation", END)


# Compile workflow
policy_graph = builder.compile()


