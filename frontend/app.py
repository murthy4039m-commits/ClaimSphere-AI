import streamlit as st
import requests
from datetime import date

API_URL = "https://claimsphere-ai-ejmx.onrender.com"

st.set_page_config(
    page_title="ClaimSphere AI",
    page_icon="🚗",
    layout="centered"
)

st.title("🚗 ClaimSphere AI")
st.subheader("AI-Powered Motor Insurance Claim Investigation")
st.write("Submit your claim details and supporting evidence to generate an investigation report.")

st.divider()

with st.form("claim_form"):
    st.header("Claim Details")

    customer_name = st.text_input("Customer Name", value="Rahul Sharma")
    policy_number = st.text_input("Policy Number", value="POL-2026-10001")
    vehicle_registration = st.text_input("Vehicle Registration", value="WB12AB1234")

    accident_date = st.date_input(
        "Accident Date",
        value=date(2026, 6, 15)
    )

    accident_location = st.text_input("Accident Location", value="Kolkata")

    claim_type = st.selectbox(
        "Claim Type",
        ["Accidental Damage", "Theft", "Fire", "Natural Disaster", "Other"],
        index=0
    )

    accident_description = st.text_area(
        "Accident Description",
        value="Vehicle involved in a road accident."
    )

    reported_damage = st.text_area(
        "Reported Vehicle Damage",
        value="Front bumper damage\nBonnet damage"
    )
    st.divider()
    st.header("Supporting Evidence")

    vehicle_photos = st.file_uploader(
        "Upload Vehicle Photos (JPG, JPEG, PNG)",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True,
         help="Maximum file size: 50 MB"
    )

    accident_documents = st.file_uploader(
        "Upload Accident Evidence (PDF)",
        type=["pdf"],
        accept_multiple_files=True,
         help="Maximum file size: 50 MB"
    )

    repair_bill = st.file_uploader(
        "Upload Repair Bill (PDF)",
        type=["pdf"],
         help="Maximum file size: 50 MB"
    )

    submitted = st.form_submit_button(
        "Submit Claim & Generate Report",
        use_container_width=True
    )

if submitted:
    if not all([
        customer_name.strip(),
        policy_number.strip(),
        vehicle_registration.strip(),
        accident_location.strip(),
        accident_description.strip(),
        reported_damage.strip()
    ]):
        st.error("Please complete all required fields.")

    elif len(vehicle_photos) > 5 or len(accident_documents) > 5:
        st.error("Maximum 5 vehicle photos and 5 accident documents allowed.")

    else:
        all_uploads = vehicle_photos + accident_documents

        if repair_bill:
            all_uploads.append(repair_bill)

        max_file_size = 50 * 1024 * 1024
        max_total_size = 550 * 1024 * 1024

        oversized_files = [
            file.name for file in all_uploads
            if file.size > max_file_size
        ]

        total_size = sum(file.size for file in all_uploads)

        if oversized_files:
            st.error(
                "Each file must be 10 MB or smaller. "
                f"Oversized files: {', '.join(oversized_files)}"
            )

        elif total_size > max_total_size:
            st.error("Total upload size must not exceed 30 MB.")

        else:
            claim_data = {
                "customer_name": customer_name.strip(),
                "policy_number": policy_number.strip(),
                "vehicle_registration": vehicle_registration.strip(),
                "accident_date": accident_date.isoformat(),
                "accident_location": accident_location.strip(),
                "claim_type": claim_type,
                "accident_description": accident_description.strip(),
                "reported_damage": [
                    item.strip()
                    for item in reported_damage.splitlines()
                    if item.strip()
                ]
            }

            files = []

            for photo in vehicle_photos:
                files.append(
                    ("vehicle_photos", (photo.name, photo.getvalue(), photo.type))
                )

            for document in accident_documents:
                files.append(
                    ("accident_documents", (document.name, document.getvalue(), "application/pdf"))
                )

            if repair_bill:
                files.append(
                    ("repair_bill", (repair_bill.name, repair_bill.getvalue(), "application/pdf"))
                )

            with st.spinner("Investigating claim and generating report..."):
                try:
                    
                    if vehicle_photos or accident_documents or repair_bill:
                        response = requests.post(
                            f"{API_URL}/claims/investigate-with-evidence",
                            data={"claim_data": __import__("json").dumps(claim_data)},
                            files=files,
                            timeout=900
                        )
                    else:
                        response = requests.post(
                            f"{API_URL}/claims/investigate",
                            json=claim_data,
                            timeout=900
                        )
                    if response.status_code == 200:
                        if "application/pdf" in response.headers.get("content-type", ""):
                            st.success("Investigation completed. Your report is ready!")

                            st.download_button(
                                label="Download Investigation Report (PDF)",
                                data=response.content,
                                file_name="claimsphere_investigation_report.pdf",
                                mime="application/pdf",
                                use_container_width=True
                            )
                        else:
                            st.error("The server did not return a PDF report.")

                    else:
                        st.error(f"Investigation failed (HTTP {response.status_code})")
                        st.write("Content-Type:", response.headers.get("content-type"))
                        st.write("Server:", response.headers.get("server"))
                        st.code(repr(response.text[:3000]))

                
                except requests.exceptions.Timeout as exc:
                    st.error("Investigation request timed out.")
                    st.write("Exception type:", type(exc).__name__)
                    st.code(repr(exc))

                except requests.exceptions.RequestException as exc:
                    st.error("Could not connect to the ClaimSphere AI backend.")
                    st.write("Exception type:", type(exc).__name__)
                    st.code(repr(exc))
                