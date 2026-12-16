from unittest.mock import patch

from claimsphere_ai.agents.policy_analysis_agent import (
    run_policy_clause_analysis,
)
from claimsphere_ai.schemas.policy_schema import (
    PolicyRAGResult,
    PolicyClauseReference,
    PolicyCoverageAnalysisResult,
)

from claimsphere_ai.schemas.policy_schema import PolicyClauseFinding

def test_policy_analysis_with_no_retrieved_clauses():

    rag_result = PolicyRAGResult(
        query="Accidental vehicle damage",
        retrieved_clauses=[],
        status="not_found",
    )

    result = run_policy_clause_analysis(
        claim_context="Synthetic accidental vehicle damage claim.",
        policy_rag_result=rag_result,
    )

    assert result.coverage_status == "unclear"
    assert result.supporting_findings == []


@patch("claimsphere_ai.agents.policy_analysis_agent.get_structured_llm")
def test_policy_analysis_with_potential_coverage(mock_get_llm):

    expected_result = PolicyCoverageAnalysisResult(
        coverage_status="potentially_applicable",
        analysis_summary="Accidental damage may be covered.",
        applicable_coverages=["Own damage"],
        supporting_findings=[
            PolicyClauseFinding(
                finding="Main coverage grant.",
                source="sample_policy.pdf",
                page=1,
                supporting_clause=(
                    "The Company will indemnify the insured "
                    "against loss or damage to the vehicle insured."
                ),
            ),
            PolicyClauseFinding(
                finding="Accidental peril.",
                source="sample_policy.pdf",
                page=1,
                supporting_clause="vi. by accidental external means;",
            ),
        ],
    )

    mock_llm = mock_get_llm.return_value
    mock_llm.invoke.return_value = expected_result

    rag_result = PolicyRAGResult(
        query="Accidental vehicle damage",
        status="found",
        retrieved_clauses=[
            PolicyClauseReference(
                source="sample_policy.pdf",
                page=1,
                content=(
                    "The Company will indemnify the insured "
                    "against loss or damage to the vehicle insured. "
                    "vi. by accidental external means;"
                ),
            )
        ],
    )

    result = run_policy_clause_analysis(
        claim_context="Synthetic accidental vehicle damage claim.",
        policy_rag_result=rag_result,
    )

    assert result.coverage_status == "potentially_applicable"
    assert len(result.supporting_findings) == 2
    mock_llm.invoke.assert_called_once()
@patch("claimsphere_ai.agents.policy_analysis_agent.get_structured_llm")
def test_policy_analysis_with_potential_exclusion(mock_get_llm):

    expected_result = PolicyCoverageAnalysisResult(
    coverage_status="potential_exclusion",
    analysis_summary="A policy exclusion may apply.",
    potential_exclusions=["Wear and tear"],
    supporting_findings=[
        PolicyClauseFinding(
            finding="Wear and tear is excluded.",
            source="sample_policy.pdf",
            page=5,
            supporting_clause=(
                "Loss caused by wear and tear is excluded."
            ),
        )
    ],
)

    mock_llm = mock_get_llm.return_value
    mock_llm.invoke.return_value = expected_result

    rag_result = PolicyRAGResult(
        query="Vehicle wear and tear exclusion",
        status="found",
        retrieved_clauses=[
            PolicyClauseReference(
                source="sample_policy.pdf",
                page=5,
                content="Loss caused by wear and tear is excluded.",
            )
        ],
    )

    result = run_policy_clause_analysis(
        claim_context="Synthetic vehicle damage claim.",
        policy_rag_result=rag_result,
    )

    assert result.coverage_status == "potential_exclusion"
    assert "Wear and tear" in result.potential_exclusions
    mock_llm.invoke.assert_called_once()