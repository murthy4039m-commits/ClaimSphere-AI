
from langchain_core.messages import HumanMessage, SystemMessage

from claimsphere_ai.services.llm_service import get_structured_llm
from claimsphere_ai.schemas.policy_schema import (
    PolicyRAGResult,
    PolicyCoverageAnalysisResult,
)


SYSTEM_PROMPT = """
You are an Insurance Policy Clause Analysis Assistant.

Your task is to analyse retrieved insurer policy clauses
against the supplied motor insurance claim details.

RULES:

1. Use only the retrieved policy clauses as evidence.
2. Never invent policy terms, coverage, exclusions, or conditions.
3. Identify clauses that may apply to the reported claim.
4. Explain potentially relevant exclusions and limitations.
5. Identify missing information required for further assessment.
6. Every supporting finding must reference an actual retrieved
   source and page number.
7. Do not create supporting findings without evidence.
8. If the retrieved clauses are insufficient, return an unclear
   coverage status and explain the limitation.
9. Distinguish potential coverage from confirmed coverage.
10. Never approve or reject an insurance claim.
11. Never treat policy wording alone as proof of fraud.
12. Recommend human review for the final coverage decision.

Use these coverage_status values:

- potentially_applicable:
  Retrieved clauses indicate that coverage may apply.

- potential_exclusion:
  Retrieved clauses indicate a potentially relevant exclusion.

- unclear:
  Evidence is insufficient to reach either conclusion.

Be cautious, evidence-based, and explainable.
"""


def run_policy_clause_analysis(
    claim_context: str,
    policy_rag_result: PolicyRAGResult,
) -> PolicyCoverageAnalysisResult:
    """Analyse retrieved policy clauses against claim details."""

    if not policy_rag_result.retrieved_clauses:
        return PolicyCoverageAnalysisResult(
            coverage_status="unclear",
            analysis_summary=(
                "Policy analysis could not be performed because "
                "no relevant policy clauses were retrieved."
            ),
        )

    structured_llm = get_structured_llm(
        PolicyCoverageAnalysisResult
    )

    retrieved_clauses = "\n\n".join(
        (
            f"Source: {clause.source}\n"
            f"Page: {clause.page}\n"
            f"Clause:\n{clause.content}"
        )
        for clause in policy_rag_result.retrieved_clauses
    )

    response = structured_llm.invoke(
        [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(
                content=(
                    f"Claim details:\n{claim_context}\n\n"
                    f"Retrieved policy clauses:\n"
                    f"{retrieved_clauses}\n\n"
                    "Analyse the claim using only the supplied "
                    "policy clauses. Include source and page "
                    "references for every supporting finding."
                )
            ),
        ]
    )

    return response
