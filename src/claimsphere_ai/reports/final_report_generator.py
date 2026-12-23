
from datetime import datetime
from pathlib import Path
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,KeepTogether,)


def _value(obj, field, default=None):
    """Read a field from either a dictionary or a Pydantic model."""
    if obj is None:
        return default
    if isinstance(obj, dict):
        return obj.get(field, default)
    return getattr(obj, field, default)


def _display(value):
    """Convert values into readable report text."""
    if value is None:
        return "Not available"

    if isinstance(value, (list, tuple, set)):
        return ", ".join(str(item) for item in value) or "None"

    if isinstance(value, dict):
        return "; ".join(
            f"{key}: {_display(item)}"
            for key, item in value.items()
        ) or "None"

    return str(value)


def _safe_text(value):
    """Escape text before inserting it into a ReportLab paragraph."""
    from xml.sax.saxutils import escape
    return escape(_display(value))


def _add_section(story, title, styles):
    story.append(Spacer(1, 5 * mm))

    heading = Paragraph(title, styles["Heading2"])
    heading.keepWithNext = True
    story.append(heading)

    story.append(Spacer(1, 2 * mm))

def _add_field(story, label, value, styles):
    text = (
        f"<b>{_safe_text(label)}:</b> "
        f"{_safe_text(value)}"
    )
    story.append(Paragraph(text, styles["BodyText"]))
    story.append(Spacer(1, 2 * mm))


def _add_list(story, title, items, styles):
    if not items:
        return

    story.append(Paragraph(f"<b>{_safe_text(title)}</b>", styles["BodyText"]))

    for item in items:
        story.append(
            Paragraph(
                f"&bull; {_safe_text(item)}",
                styles["BodyText"],
            )
        )


def _add_model_list(story, title, items, fields, styles):
    if not items:
        return

    _add_section(story, title, styles)

    for item in items:
        for field, label in fields:
            value = _value(item, field)
            if value is not None:
                _add_field(story, label, value, styles)


def _header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(20 * mm, 12 * mm, "ClaimSphere AI | Investigation Report")
    canvas.drawRightString(
        A4[0] - 20 * mm,
        12 * mm,
        f"Page {doc.page}",
    )
    canvas.restoreState()


def generate_final_report(
    state: dict,
    output_dir: str = "reports/generated",
) -> str:
    """
    Generate a PDF report from the final or partial LangGraph state.

    Returns the generated PDF file path.
    """

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    submission = state.get("claim_submission")
    policy_number = (
        _value(submission, "policy_number")
        or state.get("policy_number")
        or "unknown_policy"
    )

    safe_policy_number = re.sub(
        r"[^A-Za-z0-9_-]",
        "_",
        str(policy_number),
    )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    pdf_path = output_path / f"claim_report_{safe_policy_number}_{timestamp}.pdf"

    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="ReportTitle",
            parent=styles["Title"],
            alignment=TA_CENTER,
            textColor=colors.HexColor("#17365D"),
            spaceAfter=12,
        )
    )

    story = []

    story.append(Paragraph("ClaimSphere AI", styles["ReportTitle"]))
    story.append(
        Paragraph(
            "Motor Insurance Claim Investigation Report",
            styles["Heading2"],
        )
    )
    story.append(Spacer(1, 4 * mm))

    _add_field(
        story,
        "Report generated",
        datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
        styles,
    )

    _add_field(
        story,
        "Investigation status",
        "Completed" if state.get("fraud_result") else "Partial / Incomplete",
        styles,
    )

    if state.get("error"):
        _add_field(story, "Workflow message", state["error"], styles)

    # Claim summary
    _add_section(story, "1. Claim Summary", styles)

    claim_fields = [
        ("customer_name", "Customer name"),
        ("policy_number", "Policy number"),
        ("vehicle_registration", "Vehicle registration"),
        ("accident_date", "Accident date"),
        ("accident_location", "Accident location"),
        ("claim_type", "Claim type"),
        ("accident_description", "Accident description"),
        ("reported_damage", "Reported damage"),
    ]

    if submission:
        for field, label in claim_fields:
            value = _value(submission, field)
            if value is not None:
                _add_field(story, label, value, styles)
    else:
        story.append(
            Paragraph(
                "Claim submission details are not available.",
                styles["BodyText"],
            )
        )


    # Policy verification
    policy = state.get("policy_result")
    _add_section(story, "2. Policy Verification", styles)

    if policy:
        for field, label in [
            ("policy_found", "Policy found"),
            ("policy_valid_on_accident_date", "Valid on accident date"),
            ("customer_identity_status", "Customer identity status"),
            ("vehicle_registration_status", "Registration status"),
            ("policy_type", "Policy type"),
            ("insurer_name", "Insurer"),
            ("start_date", "Policy start date"),
            ("end_date", "Policy end date"),
            ("sum_insured", "Sum insured"),
            ("verification_message", "Verification result"),
        ]:
            value = _value(policy, field)
            if value is not None:
                _add_field(story, label, value, styles)

        _add_model_list(
            story,
            "Coverages",
            _value(policy, "coverages", []),
            [
                ("coverage_name", "Coverage"),
                ("coverage_limit", "Coverage limit"),
                ("deductible", "Deductible"),
            ],
            styles,
        )

        _add_model_list(
            story,
            "Exclusions",
            _value(policy, "exclusions", []),
            [
                ("exclusion_name", "Exclusion"),
                ("description", "Description"),
            ],
            styles,
        )
    else:
        _add_field(story, "Result", "Policy verification not available", styles)

    # Policy RAG
    rag = state.get("policy_rag_result")
    _add_section(story, "3. Policy Document Retrieval", styles)

    if rag:
        _add_field(story, "Retrieval status", _value(rag, "status"), styles)
        _add_field(story, "Search query", _value(rag, "query"), styles)

        for clause in _value(rag, "retrieved_clauses", []):
            _add_field(story, "Source", _value(clause, "source"), styles)
            _add_field(story, "Page", _value(clause, "page"), styles)
            _add_field(story, "Retrieved clause", _value(clause, "content"), styles)
    else:
        _add_field(story, "Result", "Policy retrieval not available", styles)

    # Policy clause analysis
    analysis = state.get("policy_analysis_result")
    _add_section(story, "4. Policy Clause Analysis", styles)

    if analysis:
        for field, label in [
            ("coverage_status", "Assessment status"),
            ("analysis_summary", "Analysis summary"),
            ("applicable_coverages", "Potentially applicable coverages"),
            ("potential_exclusions", "Potential exclusions"),
            ("conditions_and_limitations", "Conditions and limitations"),
            ("missing_information", "Missing information"),
        ]:
            value = _value(analysis, field)
            if value is not None:
                _add_field(story, label, value, styles)

        story.append(
            Paragraph(
                "<b>Important:</b> Potential applicability is not confirmation "
                "or approval of insurance coverage.",
                styles["BodyText"],
            )
        )
    else:
        _add_field(story, "Result", "Policy analysis not available", styles)


    # Damage assessment
    damage = state.get("damage_result")
    _add_section(story, "5. Damage Assessment", styles)

    if damage:
        for field, label in [
            ("assessment_method", "Assessment method"),
            ("damage_summary", "Damage summary"),
            ("assessment_basis", "Assessment basis"),
        ]:
            value = _value(damage, field)
            if value is not None:
                _add_field(story, label, value, styles)

        _add_model_list(
            story,
            "Observed vehicle components",
            _value(damage, "vehicle_components", []),
            [
                ("component", "Component"),
                ("evidence_source", "Evidence source"),
                ("reported_condition", "Reported condition"),
                ("observed_condition", "Observed condition"),
                ("supporting_images", "Supporting images"),
                ("confidence", "Confidence"),
                ("requires_visual_inspection", "Visual inspection required"),
            ],
            styles,
        )

        _add_list(
            story,
            "Discrepancies",
            _value(damage, "discrepancies", []) or [],
            styles,
        )

        _add_list(
            story,
            "Limitations",
            _value(damage, "limitations", []) or [],
            styles,
        )
    else:
        _add_field(story, "Result", "Damage assessment not available", styles)

    # Vehicle identity
    identity = state.get("vehicle_identity_result")
    _add_section(story, "6. Vehicle Identity Assessment", styles)

    if identity:
        for field, label in [
            ("assessment_status", "Assessment status"),
            ("cross_image_consistency", "Cross-image consistency"),
            ("consistency_explanation", "Explanation"),
            ("discrepancies", "Discrepancies"),
            ("limitations", "Limitations"),
        ]:
            value = _value(identity, field)
            if value is not None:
                _add_field(story, label, value, styles)
    else:
        _add_field(story, "Result", "Vehicle identity assessment not available", styles)

    # Vehicle database comparison
    comparison = state.get("vehicle_comparison_result")
    _add_section(story, "7. Vehicle Database Comparison", styles)

    if comparison:
        for field, label in [
            ("policy_found", "Policy found"),
            ("registered_number", "Registered number"),
            ("observed_registration_numbers", "Observed registration numbers"),
            ("registration_match", "Registration comparison"),
            ("registered_manufacturer", "Registered manufacturer"),
            ("observed_manufacturers", "Observed manufacturers"),
            ("manufacturer_match", "Manufacturer comparison"),
            ("registered_model", "Registered model"),
            ("observed_models", "Observed models"),
            ("model_match", "Model comparison"),
            ("verification_flags", "Verification flags"),
            ("verification_summary", "Summary"),
        ]:
            value = _value(comparison, field)
            if value is not None:
                _add_field(story, label, value, styles)
    else:
        _add_field(story, "Result", "Vehicle database comparison not available", styles)

    # Accident consistency
    accident = state.get("accident_consistency_result")
    story.append(
    KeepTogether([
        Spacer(1, 5 * mm),
        Paragraph(
            "8. Accident Consistency Assessment",
            styles["Heading2"],
        ),
    ])
)
    if accident:
        for field, label in [
            ("assessment_status", "Assessment status"),
            ("check_result", "Check result"),
            ("assessment_summary", "Summary"),
            ("supporting_evidence", "Supporting evidence"),

        ]:
            value = _value(accident, field)
            if value is not None:
                _add_field(story, label, value, styles)

        limitations = _value(accident, "limitations", []) or []

        unique_limitations = [
            item for item in dict.fromkeys(limitations)
            if "No independent accident evidence was supplied" not in item
        ]

        _add_list(story, "Limitations", unique_limitations, styles)
        _add_model_list(
            story,
            "Identified inconsistencies",
            _value(accident, "inconsistencies", []),
            [
                ("inconsistency", "Inconsistency"),
                ("customer_statement", "Customer statement"),
                ("conflicting_evidence", "Conflicting evidence"),
                ("severity", "Severity"),
            ],
            styles,
        )
    else:
        _add_field(story, "Result", "Accident consistency assessment not available", styles)


    # Accident evidence extraction
    evidence_results = state.get("accident_evidence_results", [])
    _add_section(story, "9. Accident Evidence Extraction", styles)

    if evidence_results:
        _add_model_list(
            story,
            "Extracted evidence details",
            evidence_results,
            [
                ("document_type", "Document type"),
                ("report_reference", "Report reference"),
                ("accident_date", "Extracted accident date"),
                ("accident_location", "Extracted location"),
                ("vehicle_registration_numbers", "Registration numbers"),
                ("incident_description", "Incident description"),
                ("missing_fields", "Missing fields"),
                ("extraction_limitations", "Extraction limitations"),
            ],
            styles,
        )
    else:
        _add_field(
            story,
            "Result",
            "No accident evidence documents were provided for extraction.",
            styles,
        )


    # Document verification
    document = state.get("document_verification_result")
    _add_section(story, "10. Document Verification", styles)

    if document:
        for field, label in [
            ("assessment_status", "Assessment status"),
            ("check_result", "Check result"),
            ("document_type", "Document type"),
            ("extracted_fields", "Extracted fields"),
            ("assessment_summary", "Summary"),
            ("limitations", "Limitations"),
        ]:
            value = _value(document, field)
            if value is not None:
                _add_field(story, label, value, styles)

        _add_model_list(
            story,
            "Document findings",
            _value(document, "findings", []),
            [
                ("field_name", "Field"),
                ("extracted_value", "Extracted value"),
                ("database_value", "Database value"),
                ("finding_status", "Finding status"),
                ("explanation", "Explanation"),
            ],
            styles,
        )
    else:
        _add_field(story, "Result", "Document verification not available", styles)


    # Repair bill verification
    repair_bill = state.get("repair_bill_result")
    repair_verification = state.get("repair_bill_verification_result")
    _add_section(story, "11. Repair Bill Verification", styles)

    if repair_bill:
        for field, label in [("invoice_number", "Invoice number"), ("invoice_date", "Invoice date"), ("workshop_name", "Workshop"), ("vehicle_registration", "Vehicle registration"), ("subtotal", "Subtotal"), ("tax_amount", "Tax amount"), ("total_amount", "Total amount"), ("currency", "Currency")]:
            value = _value(repair_bill, field)
            if value is not None:
                _add_field(story, label, value, styles)

        _add_model_list(story, "Repair items", _value(repair_bill, "repair_items", []), [("description", "Description"), ("quantity", "Quantity"), ("unit_price", "Unit price"), ("amount", "Amount")], styles)

        if repair_verification:
            for field, label in [("verification_status", "Verification status"), ("total_bill_amount", "Total bill amount"), ("cost_assessment", "Cost assessment"), ("human_review_required", "Human review required")]:
                value = _value(repair_verification, field)
                if value is not None:
                    _add_field(story, label, value, styles)

            _add_model_list(story, "Repair item findings", _value(repair_verification, "verified_items", []), [("repair_description", "Repair item"), ("verification_status", "Status"), ("matching_vehicle_component", "Vehicle component"), ("explanation", "Explanation")], styles)
            _add_list(story, "Verification limitations", _value(repair_verification, "limitations", []), styles)
        else:
            _add_field(story, "Verification result", "Repair bill verification unavailable", styles)
    else:
        _add_field(story, "Result", "No repair bill supplied", styles)

    # Fraud assessment
    fraud = state.get("fraud_result")
    _add_section(story, "12. Fraud Risk Assessment", styles)

    if fraud:
        for field, label in [
            ("assessment_status", "Assessment status"),
            ("risk_level", "Risk level"),
            ("check_results", "Check results"),
            ("human_review_required", "Human review required"),
        ]:
            value = _value(fraud, field)
            if value is not None:
                _add_field(story, label, value, styles)

        # Deduplicate limitations
        limitations = _value(fraud, "limitations", []) or []

        unique_limitations = [
            item for item in dict.fromkeys(limitations)
            if "No independent accident evidence was supplied" not in item
        ]

        _add_list(story, "Limitations", unique_limitations, styles)

        # Generate a clear assessment summary
        check_results = _value(fraud, "check_results", {}) or {}

        inconclusive_checks = [
            name.replace("_", " ").title()
            for name, result in check_results.items()
            if str(result).lower() == "inconclusive"
        ]

        if inconclusive_checks:
            summary = (
                "No confirmed inconsistencies were established. "
                "However, the following checks remain inconclusive: "
                + ", ".join(inconclusive_checks)
                + ". Further human review is required."
            )
        else:
            summary = _value(fraud, "assessment_summary")

        if summary:
            _add_field(story, "Assessment summary", summary, styles)

        _add_model_list(
            story,
            "Fraud indicators",
            _value(fraud, "fraud_indicators", []),
            [
                ("indicator_name", "Indicator"),
                ("category", "Category"),
                ("severity", "Severity"),
                ("description", "Description"),
                ("supporting_evidence", "Supporting evidence"),
                ("requires_human_review", "Requires human review"),
            ],
            styles,
        )

        _add_model_list(
            story,
            "Fraud check details",
            _value(fraud, "check_details", []),
            [
                ("check_name", "Check"),
                ("status", "Status"),
                ("explanation", "Explanation"),
                ("supporting_evidence", "Supporting evidence"),
            ],
            styles,
        )
    else:
        _add_field(story, "Result", "Fraud assessment not available", styles)

    # Final notice
    _add_section(story, "13. Important Notice", styles)
    story.append(
        Paragraph(
            "This report presents the outputs and limitations of an AI-assisted "
            "investigation. Identified indicators are potential concerns, not "
            "proof of fraud. This report does not approve or reject a claim. "
            "All findings require review by an authorized human investigator.",
            styles["BodyText"],
        )
    )

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
        title="ClaimSphere AI Investigation Report",
        author="ClaimSphere AI",
    )

    doc.build(
        story,
        onFirstPage=_header_footer,
        onLaterPages=_header_footer,
    )

    return str(pdf_path)
