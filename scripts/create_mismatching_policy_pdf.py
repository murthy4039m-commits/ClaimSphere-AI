
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

output_dir = Path("data/sample_documents")
output_dir.mkdir(parents=True, exist_ok=True)

pdf_path = output_dir / "mismatching_policy_document.pdf"

pdf = canvas.Canvas(str(pdf_path), pagesize=A4)

pdf.setFont("Helvetica-Bold", 18)
pdf.drawString(60, 800, "MOTOR INSURANCE CLAIM DOCUMENT")

pdf.setFont("Helvetica", 12)

details = [
    "Policy Number: POL-2026-10001",
    "Customer Name: Rahul Sharma",
    "Vehicle Registration: WB12AB9999",
    "Insurer Name: Synthetic General Insurance Ltd.",
    "Accident Date: 15-06-2026",
    "Claim Type: Motor Own Damage",
    "Reported Damage: Front bumper and bonnet",
]

y = 750

for detail in details:
    pdf.drawString(60, y, detail)
    y -= 35

pdf.setFont("Helvetica-Oblique", 10)
pdf.drawString(60, 100, "Synthetic document created for ClaimSphere AI testing.")

pdf.save()

print(f"Sample PDF created successfully: {pdf_path}")
