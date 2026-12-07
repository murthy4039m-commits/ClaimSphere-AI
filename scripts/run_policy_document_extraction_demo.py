
from claimsphere_ai.agents.document_verification_agent import (
    extract_policy_document,
)

pdf_path = "data/sample_documents/sample_claim_document.pdf"

print("\n===== CLAIMSPHERE POLICY DOCUMENT EXTRACTION =====")

try:
    result = extract_policy_document(pdf_path)

    print("\nDOCUMENT TYPE:", result.document_type)
    print("POLICY NUMBER:", result.policy_number)
    print("CUSTOMER NAME:", result.customer_name)
    print("VEHICLE REGISTRATION:", result.vehicle_registration)
    print("INSURER NAME:", result.insurer_name)
    print("ACCIDENT DATE:", result.accident_date)
    print("CLAIM TYPE:", result.claim_type)

    print("\nREPORTED DAMAGE:")
    for item in result.reported_damage:
        print("-", item)

    print("\nMISSING FIELDS:")
    for item in result.missing_fields:
        print("-", item)

    print("\nDocument extraction completed!")

except (FileNotFoundError, ValueError) as error:
    print("Document extraction failed:", error)
