
from claimsphere_ai.rag.vector_store import get_vector_store
from claimsphere_ai.schemas.policy_schema import PolicyRAGResult, PolicyClauseReference


def retrieve_policy_context(query: str, k: int = 3) -> PolicyRAGResult:
    vector_store = get_vector_store()

    results = vector_store.similarity_search(
        query,
        k=k,
        filter={
            "insurer_name": "SBI General Insurance Company Limited",
            "uin": "IRDAN144RP0001V01201920",
        },
    )

    clauses = [
        PolicyClauseReference(
            source=doc.metadata.get("source", "Unknown"),
            page=doc.metadata.get("page", 0),
            content=doc.page_content,
        )
        for doc in results
    ]

    return PolicyRAGResult(
        query=query,
        retrieved_clauses=clauses,
        status="found" if clauses else "not_found",
    )
