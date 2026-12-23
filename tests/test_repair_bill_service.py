from unittest.mock import MagicMock, patch

from claimsphere_ai.schemas.repair_bill_schema import ExtractedRepairBill
from claimsphere_ai.services.repair_bill_service import extract_repair_bill


@patch(
    "claimsphere_ai.services.repair_bill_service.get_structured_llm"
)
@patch(
    "claimsphere_ai.services.repair_bill_service.extract_pdf_text"
)
@patch(
    "claimsphere_ai.services.repair_bill_service.redact_sensitive_data"
)
def test_extract_repair_bill(
    mock_redact,
    mock_extract,
    mock_get_llm,
):
    mock_extract.return_value = "Invoice INV-101. Total: 25000"
    mock_redact.return_value = "Invoice INV-101. Total: 25000"

    expected = ExtractedRepairBill(
        invoice_number="INV-101",
        total_amount=25000,
    )

    mock_llm = MagicMock()
    mock_llm.invoke.return_value = expected
    mock_get_llm.return_value = mock_llm

    result = extract_repair_bill("repair_bill.pdf")

    assert result.invoice_number == "INV-101"
    assert result.total_amount == 25000
    mock_get_llm.assert_called_once_with(ExtractedRepairBill)
    mock_llm.invoke.assert_called_once()
    