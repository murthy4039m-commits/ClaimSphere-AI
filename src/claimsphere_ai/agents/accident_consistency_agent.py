from claimsphere_ai.services.llm_service import get_structured_llm
from claimsphere_ai.schemas.claim_schema import ClaimIntake
from claimsphere_ai.schemas.damage_schema import DamageAssessment
from claimsphere_ai.schemas.policy_schema import PolicyVerificationResult
from claimsphere_ai.schemas.investigation_schema import AccidentConsistencyAssessment, AccidentEvidenceExtraction, AccidentInconsistency

def assess_accident_consistency(claim_details: ClaimIntake, damage_assessment: DamageAssessment | None = None, independent_evidence: list[AccidentEvidenceExtraction] | None = None, policy_result: PolicyVerificationResult | None = None) -> AccidentConsistencyAssessment:

    if not claim_details.accident_description.strip():
        return AccidentConsistencyAssessment(assessment_status="incomplete", check_result="inconclusive", assessment_summary="Accident description is unavailable.", limitations=["Insufficient customer information."])

    evidence_data = [item.model_dump(mode="json") for item in independent_evidence] if independent_evidence else []


    policy_information = (
    f"Policy start date: {policy_result.start_date}\n"
    f"Policy end date: {policy_result.end_date}\n"
    f"Vehicle registration: {policy_result.vehicle_registration}\n"
    f"Policy valid on reported date: {policy_result.policy_valid_on_accident_date}"
    if policy_result
    else "No policy information available."
    )
    prompt = f"""
    You are an insurance claims investigation assistant.

    Investigate whether the customer's reported accident circumstances
    are consistent with the available evidence.

    CUSTOMER CLAIM INFORMATION:
    Accident date: {claim_details.accident_date}
    Accident description: {claim_details.accident_description}
    Reported damaged components: {claim_details.vehicle_damage}

    
    POLICY DATABASE INFORMATION:
    {policy_information}
    

    INDEPENDENT ACCIDENT EVIDENCE:
    {evidence_data}

    DAMAGE ASSESSMENT:
    {damage_assessment.model_dump_json(indent=2) if damage_assessment else "No damage assessment available."}

    INVESTIGATION INSTRUCTIONS:

    1. Compare the customer's accident date with dates recorded in independent evidence.
    2. Compare accident locations and vehicle registration numbers where available.
    3. Compare the reported accident circumstances with police reports, witness statements and other incident records.
    4. Check whether an independently reported accident date falls outside the policy validity period while the customer-reported date falls inside it.
    5. Treat material date differences as investigation findings requiring verification.
    6. Do not assume that a submitted document is authentic or independently verified.
    7. Treat missing information as inconclusive, not as evidence of wrongdoing.
    8. Do not assume that different damage locations prove different accidents.
    9. Avoid duplicating damage discrepancies already identified by the damage assessment.
    10. Never accuse the customer of fraud.
    11. Include the specific conflicting dates or details in the findings.
    12. If independent evidence is unavailable, clearly state this limitation.

    Set check_result to:
    - flagged: a supported material inconsistency exists.
    - clear: sufficient evidence was checked and no inconsistency was identified.
    - inconclusive: available evidence is insufficient.

    Return the structured assessment.
    """

    llm = get_structured_llm(AccidentConsistencyAssessment)
    result = llm.invoke(prompt)

    if not independent_evidence:
        result.assessment_status = "incomplete"

        result.limitations.append(
            "No independent accident evidence was supplied. "
            "Accident circumstances could not be independently corroborated."
        )

        if result.check_result == "clear":
            result.check_result = "inconclusive"

    if claim_details.accident_date and policy_result and policy_result.start_date and policy_result.end_date:
        customer_date = claim_details.accident_date
        customer_date_valid = policy_result.start_date <= customer_date <= policy_result.end_date
        policy_registration = (policy_result.vehicle_registration or "").replace(" ", "").upper()

        for evidence in independent_evidence or []:
            evidence_registration_matches = any(registration.replace(" ", "").upper() == policy_registration for registration in evidence.vehicle_registration_numbers)
            evidence_date = evidence.accident_date

            if evidence_registration_matches and evidence_date and evidence_date != customer_date:
                evidence_date_valid = policy_result.start_date <= evidence_date <= policy_result.end_date
                severity = "high" if customer_date_valid and not evidence_date_valid else "medium"

                existing_finding = any("date" in item.inconsistency.lower() and "police" in item.conflicting_evidence.lower() for item in result.inconsistencies)

                if not existing_finding:
                    result.inconsistencies.append(AccidentInconsistency(inconsistency="Accident date differs between the customer claim and independent evidence.", customer_statement=f"Customer-reported accident date: {customer_date}.", conflicting_evidence=f"{evidence.document_type} ({evidence.report_reference or 'Reference unavailable'}) records {evidence_date} for the policy vehicle.", severity=severity))

                result.check_result = "flagged"
                result.assessment_summary += " A deterministic date check also confirmed that the customer-reported date and independent evidence date differ."
                result.supporting_evidence.append(f"Customer date: {customer_date}; independent evidence date: {evidence_date}; customer date within policy: {customer_date_valid}; independent evidence date within policy: {evidence_date_valid}.")

    return result