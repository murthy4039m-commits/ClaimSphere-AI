
import re
from langchain_core.messages import BaseMessage

def redact_sensitive_data(text: str) -> str:
    """Redact labelled sensitive identifiers from extracted document text."""

    if not text:
        return text

    # Redact Aadhaar numbers only when identified by an Aadhaar label.
    text = re.sub(
        r"(?i)\b(aadhaar|aadhar)\s*(?:number|no\.?)?\s*[:\-]?\s*\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b",
        r"\1: [REDACTED]",
        text,
    )

    # Redact labelled driving licence numbers.
    text = re.sub(
        r"(?i)\b(driving licence|driving license|driver'?s licence|driver'?s license|dl)\s*(?:number|no\.?)?\s*[:\-]?\s*[A-Z0-9/-]{8,20}\b",
        r"\1: [REDACTED]",
        text,
    )


        # Redact labelled Indian mobile phone numbers.
    text = re.sub(
        r"(?i)\b(mobile|phone|contact|telephone)\s*(?:number|no\.?)?\s*[:\-]?\s*(?:\+91[\s\-]?)?[6-9]\d{9}\b",
        r"\1: [REDACTED]",
        text,
    )
    return text


