
from claimsphere_ai.agents.document_verification_agent import (
    extract_policy_document,
)
from claimsphere_ai.database.connection import SessionLocal
from claimsphere_ai.services.document_verification_service import (
    verify_policy_document,
)

PDF_PATH = "data/sample_documents/mismatching_policy_document.pdf"

print("\n===== CLAIMSPHERE DOCUMENT VERIFICATION =====")

# Step 1: Extract information from PDF
document = extract_policy_document(PDF_PATH)

print("\nPDF INFORMATION EXTRACTED:")
print("Policy Number:", document.policy_number)
print("Customer:", document.customer_name)
print("Vehicle:", document.vehicle_registration)

# Step 2: Compare against PostgreSQL
session = SessionLocal()

try:
    result = verify_policy_document(session, document)

    print("\n===== VERIFICATION RESULTS =====")
    print("Assessment Status:", result.assessment_status)
    print("Check Result:", result.check_result)

    print("\nFIELD COMPARISONS:")

    for finding in result.findings:
        print(f"\nField: {finding.field_name}")
        print("PDF Value:", finding.extracted_value)
        print("Database Value:", finding.database_value)
        print("Result:", finding.finding_status)
        print("Explanation:", finding.explanation)

    print("\nSUMMARY:")
    print(result.assessment_summary)

    print("\nLIMITATIONS:")
    for limitation in result.limitations:
        print("-", limitation)

finally:
    session.close()
