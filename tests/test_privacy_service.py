
from claimsphere_ai.services.privacy_service import redact_sensitive_data


def test_redacts_aadhaar_number():
    text = "Aadhaar: 1234 5678 9012"
    result = redact_sensitive_data(text)
    assert "1234 5678 9012" not in result
    assert "[REDACTED]" in result


def test_redacts_driving_licence_number():
    text = "Driving Licence: WB1234567890123"
    result = redact_sensitive_data(text)
    assert "WB1234567890123" not in result
    assert "[REDACTED]" in result


def test_preserves_customer_name():
    text = "Name: Rahul Sharma"
    result = redact_sensitive_data(text)
    assert "Rahul Sharma" in result


def test_handles_empty_text():
    assert redact_sensitive_data("") == ""

def test_preserves_unlabelled_12_digit_number():
    text = "Policy reference: 123456789012"
    result = redact_sensitive_data(text)
    assert "123456789012" in result

def test_redacts_labelled_indian_phone_number():
    text = "Mobile: 9876543210, Policy: 123456789012"
    result = redact_sensitive_data(text)

    assert "9876543210" not in result
    assert "[REDACTED]" in result
    assert "123456789012" in result