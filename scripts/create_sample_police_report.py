from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


output_path = Path("data/sample_documents/sample_police_report.pdf")
output_path.parent.mkdir(parents=True, exist_ok=True)

document = SimpleDocTemplate(str(output_path), pagesize=A4)
styles = getSampleStyleSheet()

content = [
    Paragraph("SAMPLE POLICE ACCIDENT REPORT", styles["Title"]),
    Spacer(1, 20),
    Paragraph("Report Reference: FIR-2025-1042", styles["Normal"]),
    Paragraph("Accident Date: 28 December 2025", styles["Normal"]),
    Paragraph("Accident Time: 18:30", styles["Normal"]),
    Paragraph("Accident Location: Kolkata, West Bengal", styles["Normal"]),
    Paragraph("Vehicle Registration: WB12AB1234", styles["Normal"]),
    Spacer(1, 15),
    Paragraph(
        "Incident Description: A road accident involving the "
        "vehicle bearing registration number WB12AB1234 was "
        "reported at the above location and date.",
        styles["BodyText"],
    ),
    Spacer(1, 15),
    Paragraph(
        "This is a synthetic document created solely for software testing. "
        "It is not an actual police report or official record.",
        styles["Italic"],
    ),
]

document.build(content)

print(f"Sample police report created: {output_path}")