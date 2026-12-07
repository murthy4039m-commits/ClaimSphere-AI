from claimsphere_ai.agents.accident_evidence_agent import extract_accident_evidence


result = extract_accident_evidence("data/sample_documents/sample_police_report.pdf")

print("\n===== ACCIDENT EVIDENCE EXTRACTION =====")
print("Document Type:", result.document_type)
print("Report Reference:", result.report_reference)
print("Accident Date:", result.accident_date)
print("Accident Time:", result.accident_time)
print("Accident Location:", result.accident_location)
print("Vehicle Registrations:", result.vehicle_registration_numbers)
print("Incident Description:", result.incident_description)
print("Persons Involved:", result.persons_involved)
print("Missing Fields:", result.missing_fields)
print("Extraction Limitations:", result.extraction_limitations)