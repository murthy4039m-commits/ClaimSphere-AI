
from claimsphere_ai.services.llm_service import get_structured_llm
from claimsphere_ai.services.document_extraction_service import (
    extract_pdf_text,
)
from claimsphere_ai.schemas.document_schema import (
    ExtractedClaimDocument,
)

from claimsphere_ai.services.privacy_service import redact_sensitive_data


def extract_policy_document(
    pdf_path: str,
) -> ExtractedClaimDocument:
    """
    Extract structured information from an insurance policy PDF.
    """

    document_text = redact_sensitive_data(extract_pdf_text(pdf_path))

    prompt = f"""
        You are an insurance document information extraction assistant.

        Extract information from the supplied insurance policy document.

        DOCUMENT CONTENT:
        {document_text}

        EXTRACTION RULES:
        1. Extract only information explicitly present in the document.
        2. Do not invent missing values.
        3. Use None for fields that cannot be identified.
        4. Extract the policy number exactly as written.
        5. Extract the customer name exactly as written.
        6. Extract the vehicle registration exactly as written.
        7. Extract the insurer name.
        8. Extract the accident date only if explicitly present.
        9. Extract the policy type or claim type if available.
        10. List important missing fields in missing_fields.
        11. Set document_type to "insurance_policy".

        Return the extracted information using the requested schema.
        """

    llm = get_structured_llm(ExtractedClaimDocument)

    return llm.invoke(prompt)
