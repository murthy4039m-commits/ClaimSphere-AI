from claimsphere_ai.rag.policy_retriever import retrieve_policy_context
from claimsphere_ai.schemas.policy_schema import PolicyRAGResult


def run_policy_rag(query: str) -> PolicyRAGResult:
    """Retrieve relevant clauses from insurer policy documents."""

    return retrieve_policy_context(query=query, k=5)