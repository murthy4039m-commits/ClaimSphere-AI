
from claimsphere_ai.rag.policy_retriever import retrieve_policy_context
from claimsphere_ai.agents.policy_analysis_agent import (
    run_policy_clause_analysis,
)


query = "Under Section I, what accidental loss or damage to the insured private car is covered?"

result = retrieve_policy_context(query, k=5)

print("\n===== SBI POLICY RETRIEVAL =====")
print("Status:", result.status)
print("Retrieved chunks:", len(result.retrieved_clauses))


for i, clause in enumerate(result.retrieved_clauses, 1):
    print(f"\n===== CHUNK {i} | PAGE {clause.page} =====")
    print(clause.content)

claim_context = """
Vehicle: Private car
Claim type: Accidental Damage
Reported damage: Front bumper and bonnet
Accident description: Vehicle sustained damage in a road accident.
"""

analysis = run_policy_clause_analysis(
    claim_context=claim_context,
    policy_rag_result=result,
)

print("\n===== POLICY COVERAGE ANALYSIS =====")
print(analysis.model_dump_json(indent=2))
