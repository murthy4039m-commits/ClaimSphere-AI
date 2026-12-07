from claimsphere_ai.graph.policy_graph import policy_graph


claim_description = (
    "My Maruti Suzuki Swift met with an accident on 15 June 2026. "
    "The front bumper and bonnet were damaged."
)

result = policy_graph.invoke({
    "claim_description": claim_description,
    "policy_number": "POL-2026-10001",
    "accident_evidence_paths": [
        "data/sample_documents/sample_police_report.pdf"
    ],
})

print("\n===== ACCIDENT EVIDENCE GRAPH DEMO =====")
print("Workflow Error:", result.get("error"))

print("\nCUSTOMER ACCIDENT DATE:")
print(result.get("claim_details").accident_date if result.get("claim_details") else None)

print("\nPOLICY VALIDITY:")
print(result.get("policy_result").start_date if result.get("policy_result") else None)
print(result.get("policy_result").end_date if result.get("policy_result") else None)

print("\nEXTRACTED POLICE REPORT:")
for evidence in result.get("accident_evidence_results", []):
    print(evidence.model_dump_json(indent=2))

print("\nACCIDENT CIRCUMSTANCES RESULT:")
assessment = result.get("accident_consistency_result")
if assessment:
    print(assessment.model_dump_json(indent=2))