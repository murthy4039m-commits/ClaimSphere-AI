from pathlib import Path
from pypdf import PdfReader


def extract_accident_evidence_text(pdf_path: str) -> str:
    file_path = Path(pdf_path)

    if not file_path.exists():
        raise FileNotFoundError(f"Evidence document not found: {pdf_path}")

    if file_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF evidence documents are supported.")

    reader = PdfReader(str(file_path))

    if reader.is_encrypted:
        raise ValueError("Encrypted PDF documents are not supported.")

    extracted_pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""

        if page_text.strip():
            extracted_pages.append(f"Page {page_number}:\n{page_text}")

    if not extracted_pages:
        raise ValueError("No readable text found in the evidence PDF. Scanned documents require OCR.")

    return "\n\n".join(extracted_pages)