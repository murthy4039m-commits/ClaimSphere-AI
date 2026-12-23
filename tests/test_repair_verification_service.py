from unittest.mock import MagicMock, patch

from claimsphere_ai.schemas.damage_schema import DamageAssessment
from claimsphere_ai.schemas.repair_bill_schema import ExtractedRepairBill
from claimsphere_ai.schemas.repair_verification_schema import (
    RepairBillVerification,
)
from claimsphere_ai.services.repair_verification_service import (
    verify_repair_bill,
)


@patch(
    "claimsphere_ai.services.repair_verification_service.get_structured_llm"
)
def test_verify_repair_bill(mock_get_llm):
    repair_bill = ExtractedRepairBill(
        invoice_number="INV-101",
        total_amount=25000,
    )

    damage = DamageAssessment(
        assessment_method="image",
        damage_summary="Front bumper damage observed.",
    )

    expected = RepairBillVerification(
        verification_status="consistent",
        total_bill_amount=25000,
        cost_assessment="Item-level review required.",
        human_review_required=True,
    )

    mock_llm = MagicMock()
    mock_llm.invoke.return_value = expected
    mock_get_llm.return_value = mock_llm

    result = verify_repair_bill(repair_bill, damage)

    assert result.verification_status == "consistent"
    assert result.total_bill_amount == 25000
    assert result.human_review_required is True
    mock_get_llm.assert_called_once_with(RepairBillVerification)