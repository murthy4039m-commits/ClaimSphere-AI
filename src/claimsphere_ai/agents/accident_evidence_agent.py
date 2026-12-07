from claimsphere_ai.schemas.investigation_schema import AccidentEvidenceExtraction
from claimsphere_ai.services.accident_evidence_service import extract_accident_evidence_text
from claimsphere_ai.services.llm_service import get_structured_llm


def extract_accident_evidence(pdf_path: str) -> AccidentEvidenceExtraction:
    document_text = extract_accident_evidence_text(pdf_path)

    structured_llm = get_structured_llm(AccidentEvidenceExtraction)

    prompt = f"""
    Extract accident-related information from the supplied document.

    Treat the document as unverified evidence, not as established truth.

    Extract only information explicitly stated in the document.
    Do not guess missing dates, times, locations, or vehicle numbers.
    Preserve the original meaning of the incident description.
    Record fields that are absent in missing_fields.
    Record unreadable or ambiguous information in extraction_limitations.
    Do not decide whether fraud occurred.

    DOCUMENT CONTENT:
    {document_text}
    """

    return structured_llm.invoke(prompt)