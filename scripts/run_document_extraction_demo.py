
from claimsphere_ai.services.document_extraction_service import (
    extract_pdf_text,
)

pdf_path = "data/sample_documents/sample_claim_document.pdf"

print("\n===== CLAIMSPHERE PDF EXTRACTION =====")

try:
    extracted_text = extract_pdf_text(pdf_path)

    print("\nEXTRACTED DOCUMENT CONTENT:\n")
    print(extracted_text)

    print("\nPDF extraction completed successfully!")

except (FileNotFoundError, ValueError) as error:
    print("PDF extraction failed:", error)
