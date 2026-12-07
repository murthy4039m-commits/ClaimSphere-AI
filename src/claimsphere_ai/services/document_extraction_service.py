
from pathlib import Path
from pypdf import PdfReader


def extract_pdf_text(pdf_path: str) -> str:
    """
    Extract text from all pages of a PDF document.
    """

    file_path = Path(pdf_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"PDF document not found: {pdf_path}"
        )

    if file_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF documents are supported.")

    reader = PdfReader(str(file_path))

    if reader.is_encrypted:
        raise ValueError("Encrypted PDF documents are not supported.")

    extracted_pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text()

        if page_text:
            extracted_pages.append(
                f"Page {page_number}:\n{page_text}"
            )

    extracted_text = "\n\n".join(extracted_pages).strip()

    if not extracted_text:
        raise ValueError(
            "No readable text found in the PDF document."
        )

    return extracted_text
