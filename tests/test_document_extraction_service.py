from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pymupdf
import pytest

from claimsphere_ai.services.document_extraction_service import (
    extract_pdf_text,
)


def create_pdf(path, text=None):
    document = pymupdf.open()
    page = document.new_page()

    if text:
        page.insert_text((50, 50), text)

    document.save(path)
    document.close()


def test_extract_text_from_normal_pdf(tmp_path):
    pdf_path = tmp_path / "normal.pdf"
    create_pdf(pdf_path, "ClaimSphere test document")

    result = extract_pdf_text(str(pdf_path))

    assert "ClaimSphere test document" in result
    assert "Page 1:" in result


@patch(
    "claimsphere_ai.services.document_extraction_service."
    "get_vision_structured_llm"
)
def test_ocr_scanned_pdf(mock_get_llm, tmp_path):
    pdf_path = tmp_path / "scanned.pdf"
    create_pdf(pdf_path)

    mock_llm = MagicMock()
    mock_llm.invoke.return_value = SimpleNamespace(
        extracted_text="Invoice Number: INV-101"
    )
    mock_get_llm.return_value = mock_llm

    result = extract_pdf_text(str(pdf_path))

    assert "Page 1:" in result
    assert "Invoice Number: INV-101" in result
    mock_get_llm.assert_called_once()


def test_missing_pdf():
    with pytest.raises(FileNotFoundError):
        extract_pdf_text("missing.pdf")


def test_unsupported_file(tmp_path):
    file_path = tmp_path / "document.txt"
    file_path.write_text("Test")

    with pytest.raises(ValueError, match="Only PDF"):
        extract_pdf_text(str(file_path))