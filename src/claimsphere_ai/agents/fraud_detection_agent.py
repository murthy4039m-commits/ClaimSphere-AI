from claimsphere_ai.schemas.fraud_schema import (
    FraudIndicator,
    FraudAssessment,
    FraudCheckDetail,
)
from claimsphere_ai.schemas.policy_schema import (
    PolicyVerificationResult,
)

from claimsphere_ai.schemas.vehicle_identity_schema import (
    VehicleIdentityAssessment,
    VehicleDatabaseComparison,
)

from claimsphere_ai.schemas.damage_schema import (
    DamageAssessment,
)


from claimsphere_ai.schemas.investigation_schema import (
    AccidentConsistencyAssessment,
    DocumentVerificationAssessment,
)
from claimsphere_ai.schemas.repair_verification_schema import RepairBillVerification

def run_fraud_detection(
    policy_result: PolicyVerificationResult | None = None,
    repair_bill_verification: RepairBillVerification | None = None,
    vehicle_identity: VehicleIdentityAssessment | None = None,
    vehicle_comparison: VehicleDatabaseComparison | None = None,
    damage_assessment: DamageAssessment | None = None,
    accident_consistency: AccidentConsistencyAssessment | None = None,
    document_verification: DocumentVerificationAssessment | None = None,
) -> FraudAssessment:

    indicators = []
    limitations = []
    check_details = []

    check_results = {
        "policy_timing": "inconclusive",
        "vehicle_identity": "inconclusive",
        "damage_discrepancy": "inconclusive",
        "accident_circumstances": "inconclusive",
        "document_integrity": "inconclusive",
        "customer_identity": "inconclusive",
        "vehicle_registration": "inconclusive",
    }

    # 1. POLICY TIMING CHECK
    if policy_result is not None:

        if not policy_result.policy_found:
            limitations.append(
                "Policy timing could not be evaluated because "
                "the policy was not found."
            )

        elif policy_result.policy_valid_on_accident_date:
            check_results["policy_timing"] = "clear"

        else:
            check_results["policy_timing"] = "flagged"

            indicators.append(
                FraudIndicator(
                    indicator_name="Policy period discrepancy",
                    category="policy_timing",
                    severity="medium",
                    description=(
                        "The reported accident date falls outside "
                        "the policy period."
                    ),
                    supporting_evidence=[
                        f"Accident date: {policy_result.accident_date}",
                        f"Policy start: {policy_result.start_date}",
                        f"Policy end: {policy_result.end_date}",
                    ],
                )
            )

    check_details.append(FraudCheckDetail(check_name="Policy Timing", status=check_results["policy_timing"], explanation="Checks whether the reported accident date falls within the policy validity period.", supporting_evidence=[f"Accident date: {getattr(policy_result, 'accident_date', 'Unavailable')}", f"Policy start: {getattr(policy_result, 'start_date', 'Unavailable')}", f"Policy end: {getattr(policy_result, 'end_date', 'Unavailable')}"] if policy_result and policy_result.policy_found else []))
    if policy_result is not None:

        if not policy_result.policy_found:
            limitations.append(
                "Vehicle registration could not be checked because "
                "the policy was not found."
            )

        elif policy_result.vehicle_registration_status == "mismatch":
            check_results["vehicle_registration"] = "flagged"

            indicators.append(
                FraudIndicator(
                    indicator_name="Vehicle registration mismatch",
                    category="vehicle_registration",
                    severity="medium",
                    description=(
                        "The vehicle registration submitted by the customer "
                        "differs from the registration stored in the policy database."
                    ),
                    supporting_evidence=[
                        f"Submitted registration: {policy_result.submitted_vehicle_registration}",
                        f"Registered vehicle: {policy_result.vehicle_registration}",
                    ],
                )
            )

        elif policy_result.vehicle_registration_status == "match":
            check_results["vehicle_registration"] = "clear"

        else:
            limitations.append(
                "Customer-submitted vehicle registration could not be compared "
                "with the policy database."
            )
    check_details.append(FraudCheckDetail(check_name="Vehicle Registration", status=check_results["vehicle_registration"], explanation="Checks whether the vehicle registration submitted by the customer matches the registration stored in the policy database.", supporting_evidence=[f"Submitted registration: {getattr(policy_result, 'submitted_vehicle_registration', 'Unavailable')}", f"Registered vehicle: {getattr(policy_result, 'vehicle_registration', 'Unavailable')}"] if policy_result and policy_result.policy_found else []))        # 2. CUSTOMER IDENTITY CHECK
    if policy_result is not None:

        if not policy_result.policy_found:
            limitations.append(
                "Customer identity could not be checked because "
                "the policy was not found."
            )

        elif policy_result.customer_identity_status == "mismatch":
            check_results["customer_identity"] = "flagged"

            indicators.append(
                FraudIndicator(
                    indicator_name="Customer identity mismatch",
                    category="customer_identity",
                    severity="medium",
                    description=(
                        "The submitted customer name differs from "
                        "the policyholder name in the database. "
                        "This requires identity verification."
                    ),
                    supporting_evidence=[
                        f"Submitted name: {policy_result.submitted_customer_name}",
                        f"Policyholder name: {policy_result.customer_name}",
                    ],
                )
            )

        elif policy_result.customer_identity_status == "match":
            check_results["customer_identity"] = "clear"

        else:
            limitations.append(
                "Customer identity comparison was not completed."
            )
    check_details.append(FraudCheckDetail(check_name="Customer Identity", status=check_results["customer_identity"], explanation="Checks whether the customer name submitted with the claim matches the policyholder name in the database.", supporting_evidence=[f"Submitted name: {getattr(policy_result, 'submitted_customer_name', 'Unavailable')}", f"Policyholder name: {getattr(policy_result, 'customer_name', 'Unavailable')}"] if policy_result and policy_result.policy_found else []))       
    # 2. VEHICLE IDENTITY CHECK
    if vehicle_comparison is not None:

        if not vehicle_comparison.policy_found:
            limitations.append(
                "Vehicle identity could not be compared because "
                "the policy was not found."
            )

        else:
            matches = [
                vehicle_comparison.registration_match,
                vehicle_comparison.manufacturer_match,
                vehicle_comparison.model_match,
            ]

            mismatches = [
                name
                for name, status in [
                    ("Registration number", matches[0]),
                    ("Manufacturer", matches[1]),
                    ("Model", matches[2]),
                ]
                if status == "mismatch"
            ]

            if mismatches:
                check_results["vehicle_identity"] = "flagged"

                indicators.append(
                    FraudIndicator(
                        indicator_name="Vehicle identity mismatch",
                        category="vehicle_identity",
                        severity="high",
                        description=(
                            "Vehicle details observed in photographs "
                            "differ from the policy database."
                        ),
                        supporting_evidence=[
                            *vehicle_comparison.verification_flags,
                        ],
                    )
                )

                inconclusive_fields = [
                    name
                    for name, status in zip(
                        ["Registration number", "Manufacturer", "Model"],
                        matches,
                    )
                    if status == "inconclusive"
                ]

                if inconclusive_fields:
                    limitations.append(
                        "The following vehicle identity details could not be "
                        "conclusively compared: " + ", ".join(inconclusive_fields) + "."
                    )

            else:
                inconclusive_fields = [
                    name
                    for name, status in zip(
                        ["Registration number", "Manufacturer", "Model"],
                        matches,
                    )
                    if status == "inconclusive"
                ]

                if inconclusive_fields:
                    check_results["vehicle_identity"] = "inconclusive"

                    limitations.append(
                        "The following vehicle identity details could not be "
                        "conclusively compared: " + ", ".join(inconclusive_fields) + "."
                    )
                else:
                    check_results["vehicle_identity"] = "clear"
    elif vehicle_identity is not None:
        if vehicle_identity.cross_image_consistency == "possible_mismatch":
            check_results["vehicle_identity"] = "flagged"

            indicators.append(
                FraudIndicator(
                    indicator_name="Cross-image vehicle inconsistency",
                    category="vehicle_identity",
                    severity="medium",
                    description=(
                        "The submitted photographs may depict "
                        "different vehicles."
                    ),
                    supporting_evidence=[
                        vehicle_identity.consistency_explanation,
                        *vehicle_identity.discrepancies,
                    ],
                )
            )

        elif vehicle_identity.cross_image_consistency == "consistent":
            limitations.append(
                "Photographs appear consistent with one vehicle, "
                "but policy identity comparison was not provided."
            )
    check_details.append(FraudCheckDetail(check_name="Vehicle Identity", status=check_results["vehicle_identity"], explanation="Compares the vehicle registration, manufacturer, and model observed in photographs against the policy database.", supporting_evidence=vehicle_comparison.verification_flags if vehicle_comparison and vehicle_comparison.policy_found else vehicle_identity.discrepancies if vehicle_identity and vehicle_identity.cross_image_consistency == "possible_mismatch" else []))

    # 3. DAMAGE DISCREPANCY CHECK
    if damage_assessment is not None:

        if damage_assessment.discrepancies:
            check_results["damage_discrepancy"] = "flagged"

            indicators.append(
                FraudIndicator(
                    indicator_name="Reported versus observed damage discrepancy",
                    category="damage_discrepancy",
                    severity="medium",
                    description=(
                        "Customer-reported damage differs from "
                        "the damage identified during assessment."
                    ),
                    supporting_evidence=[
                        *damage_assessment.discrepancies,
                    ],
                )
            )

        else:
            check_results["damage_discrepancy"] = "clear"
    check_details.append(FraudCheckDetail(check_name="Damage Discrepancy", status=check_results["damage_discrepancy"], explanation="Compares customer-reported vehicle damage with damage identified during the AI assessment.", supporting_evidence=damage_assessment.discrepancies if damage_assessment else []))
    # Accident circumstances consistency check
    if accident_consistency is not None:

        damage_scope_terms = (
            "additional damage",
            "unreported damage",
            "damaged components",
            "omission of damaged components",
            "damage not reported",
            "not disclosed",
        )

        independent_inconsistencies = [
            item for item in accident_consistency.inconsistencies
            if not (
                damage_assessment is not None
                and damage_assessment.discrepancies
                and any(term in (item.inconsistency + " " + item.conflicting_evidence).lower() for term in damage_scope_terms)
            )
        ]

        if accident_consistency.check_result == "flagged":

            if independent_inconsistencies:
                check_results["accident_circumstances"] = "flagged"

                severity = max((item.severity for item in independent_inconsistencies), key=lambda value: {"low": 1, "medium": 2, "high": 3}[value])

                indicators.append(
                    FraudIndicator(
                        indicator_name="Accident circumstances inconsistency",
                        category="accident_circumstances",
                        severity=severity,
                        description=accident_consistency.assessment_summary,
                        supporting_evidence=accident_consistency.supporting_evidence + [item.inconsistency for item in independent_inconsistencies],
                    )
                )
            else:
                check_results["accident_circumstances"] = "inconclusive"
                limitations.append(
                    "Accident circumstances findings overlap with the reported-versus-observed damage discrepancy and were not counted separately."
                )

        elif accident_consistency.check_result == "clear":
            check_results["accident_circumstances"] = "clear"

        else:
            check_results["accident_circumstances"] = "inconclusive"

        limitations.extend(accident_consistency.limitations)
    check_details.append(FraudCheckDetail(check_name="Accident Circumstances", status=check_results["accident_circumstances"], explanation="Checks whether the reported accident circumstances are consistent with the submitted accident evidence.", supporting_evidence=getattr(accident_consistency, "supporting_evidence", []) if accident_consistency else []))

    # 5. DOCUMENT INTEGRITY CHECK
    if document_verification is not None:

        if document_verification.check_result == "flagged":
            check_results["document_integrity"] = "flagged"

            mismatches = [
                item
                for item in document_verification.findings
                if item.finding_status == "mismatch"
            ]

            indicators.append(
                FraudIndicator(
                    indicator_name="Policy document information mismatch",
                    category="document_integrity",
                    severity="high",
                    description=(
                        document_verification.assessment_summary
                    ),
                    supporting_evidence=[
                        (
                            f"{item.field_name}: "
                            f"document value '{item.extracted_value}' "
                            f"differs from database value "
                            f"'{item.database_value}'"
                        )
                        for item in mismatches
                    ],
                )
            )

        elif document_verification.check_result == "clear":
            check_results["document_integrity"] = "clear"

        else:
            check_results["document_integrity"] = "inconclusive"

        limitations.extend(document_verification.limitations)
    check_details.append(FraudCheckDetail(check_name="Document Integrity", status=check_results["document_integrity"], explanation=getattr(document_verification, "assessment_summary", "Document verification was not available.") if document_verification else "Document verification was not available.", supporting_evidence=[f"{finding.field_name}: {finding.finding_status} - {finding.explanation}" for finding in document_verification.findings] if document_verification else []))

    # REPAIR BILL VERIFICATION CHECK
    if repair_bill_verification is not None:
        check_results["repair_bill"] = "inconclusive"
        if repair_bill_verification.verification_status == "inconsistent":
            check_results["repair_bill"] = "flagged"
            indicators.append(FraudIndicator(indicator_name="Repair bill discrepancy", category="repair_bill", severity="medium", description="One or more repair bill items require investigation because they are inconsistent with the available damage evidence.", supporting_evidence=[f"{item.repair_description}: {item.explanation}" for item in repair_bill_verification.verified_items if item.verification_status == "unsupported"]))
        elif repair_bill_verification.verification_status == "consistent":
            check_results["repair_bill"] = "clear"
        else:
            check_results["repair_bill"] = "inconclusive"
        limitations.extend(repair_bill_verification.limitations)
    check_details.append(FraudCheckDetail(check_name="Repair Bill Verification", status=check_results.get("repair_bill", "inconclusive"), explanation="Compares repair bill items with the available vehicle damage assessment. Unsupported items require human review and do not independently establish fraud.", supporting_evidence=[f"{item.repair_description}: {item.verification_status} - {item.explanation}" for item in repair_bill_verification.verified_items] if repair_bill_verification else []))

    # Calculate investigation risk level

    if any(item.severity == "high" for item in indicators):
        risk_level = "high"

    elif any(item.severity == "medium" for item in indicators):
        risk_level = "medium"

    elif all(
        value == "clear"
        for value in check_results.values()
    ):
        risk_level = "low"

    else:
        risk_level = "undetermined"

    if indicators:
        summary = (
            f"{len(indicators)} potential investigation indicator(s) "
            "identified. Human review is required."
        )
    else:
        summary = (
            "No potential inconsistencies were identified "
            "in the checks completed."
        )
    limitations = list(dict.fromkeys(limitations))

    return FraudAssessment(
        assessment_status=(
            "completed"
            if all(
                value != "inconclusive"
                for value in check_results.values()
            )
            else "incomplete"
        ),
        risk_level=risk_level,
        fraud_indicators=indicators,
        check_results=check_results,
        check_details=check_details,
        assessment_summary=summary,
        human_review_required=True,
        limitations=limitations,)
