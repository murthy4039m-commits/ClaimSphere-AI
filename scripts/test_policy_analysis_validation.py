from unittest.mock import patch

from claimsphere_ai.agents.policy_analysis_agent import (
    validate_supporting_findings,
    run_policy_clause_analysis,
)
from claimsphere_ai.schemas.policy_schema import (
    PolicyRAGResult,
    PolicyClauseReference,
    PolicyCoverageAnalysisResult,
    PolicyClauseFinding,
)


def create_rag_result():
    return PolicyRAGResult(
        query="What accidental damage is covered?",
        status="found",
        retrieved_clauses=[
            PolicyClauseReference(
                source="sbi_policy.pdf",
                page=1,
                content=(
                    "The Company will indemnify the insured "
                    "against loss or damage to the vehicle insured. "
                    "vi. by accidental external means;"
                ),
            )
        ],
    )


def test_valid_citations():
    rag_result = create_rag_result()

    valid_result = PolicyCoverageAnalysisResult(
        coverage_status="potentially_applicable",
        analysis_summary="Potential coverage identified.",
        supporting_findings=[
            PolicyClauseFinding(
                finding="Main vehicle damage coverage grant.",
                source="sbi_policy.pdf",
                page=1,
                supporting_clause=(
                    "The Company will indemnify the insured "
                    "against loss or damage to the vehicle insured."
                ),
            ),
            PolicyClauseFinding(
                finding="Accidental external means is a covered peril.",
                source="sbi_policy.pdf",
                page=1,
                supporting_clause="vi. by accidental external means;",
            ),
        ],
    )

    validated = validate_supporting_findings(valid_result, rag_result)

    assert len(validated.supporting_findings) == 2
    assert validated.coverage_status == "potentially_applicable"


def test_fabricated_citation():
    rag_result = create_rag_result()

    invalid_result = PolicyCoverageAnalysisResult(
        coverage_status="potentially_applicable",
        analysis_summary="Unsupported finding.",
        supporting_findings=[
            PolicyClauseFinding(
                finding="Fabricated coverage.",
                source="fake_policy.pdf",
                page=99,
                supporting_clause="This clause does not exist.",
            )
        ],
    )

    validated = validate_supporting_findings(invalid_result, rag_result)

    assert len(validated.supporting_findings) == 0
    assert validated.coverage_status == "unclear"


def test_missing_evidence():
    rag_result = create_rag_result()

    empty_result = PolicyCoverageAnalysisResult(
        coverage_status="potentially_applicable",
        analysis_summary="No evidence supplied.",
    )

    validated = validate_supporting_findings(empty_result, rag_result)

    assert validated.coverage_status == "unclear"


def test_llm_failure():
    rag_result = create_rag_result()

    with patch(
        "claimsphere_ai.agents.policy_analysis_agent.get_structured_llm",
        side_effect=RuntimeError("Simulated Gemini API failure"),
    ):
        failure_result = run_policy_clause_analysis(
            claim_context="Accidental damage to vehicle.",
            policy_rag_result=rag_result,
        )

    assert failure_result.coverage_status == "unclear"
    assert len(failure_result.supporting_findings) == 0