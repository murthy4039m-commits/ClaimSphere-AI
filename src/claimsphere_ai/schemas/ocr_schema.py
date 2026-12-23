from pydantic import BaseModel, Field


class OCRPageResult(BaseModel):
    page_number: int
    extracted_text: str = Field(
        description="All readable text extracted from the PDF page."
    )