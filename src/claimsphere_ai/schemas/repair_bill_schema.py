from pydantic import BaseModel, Field


class RepairBillItem(BaseModel):
    description: str
    quantity: float | None = None
    unit_price: float | None = None
    amount: float | None = None


class ExtractedRepairBill(BaseModel):
    document_type: str = "repair_bill"

    invoice_number: str | None = None
    invoice_date: str | None = None

    workshop_name: str | None = None
    customer_name: str | None = None
    vehicle_registration: str | None = None

    repair_items: list[RepairBillItem] = Field(
        default_factory=list
    )

    subtotal: float | None = None
    tax_amount: float | None = None
    total_amount: float | None = None
    currency: str | None = None

    source_pages: list[int] = Field(default_factory=list)
    missing_fields: list[str] = Field(default_factory=list)