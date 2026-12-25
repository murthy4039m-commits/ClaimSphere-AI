import streamlit as st
import requests
from datetime import date
import time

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
                    response = requests.post(
                        f"{API_URL}/claims/investigate-with-evidence",
                        data={"claim_data": __import__("json").dumps(claim_data)},
                        files=files,
                        timeout=900,
                    )

                    if response.status_code != 200:
                        st.error(f"Investigation submission failed (HTTP {response.status_code})")
                        st.code(repr(response.text[:3000]))

                    else:
                        job_data = response.json()
                        job_id = job_data["job_id"]
                        st.session_state["claim_job_id"] = job_id

                        st.success("Investigation submitted successfully!")

                        completed = False

                        for attempt in range(300):
                            time.sleep(5)

                            status_response = requests.get(
                                f"{API_URL}/claims/investigation-status/{job_id}",
                                timeout=30,
                            )

                            status_response.raise_for_status()
                            status = status_response.json()["status"]

                            if status == "completed":
                                completed = True
                                break

                            if status == "failed":
                                st.error("The investigation failed during processing.")
                                break

                        if completed:
                            report_response = requests.get(
                                f"{API_URL}/claims/investigation-report/{job_id}",
                                timeout=60,
                            )

                            report_response.raise_for_status()

                            st.success("Investigation completed. Your report is ready!")

                            st.download_button(
                                label="Download Investigation Report (PDF)",
                                data=report_response.content,
                                file_name="claimsphere_investigation_report.pdf",
                                mime="application/pdf",
                                use_container_width=True,
                            )

                        elif status != "failed":
                            st.warning("Investigation is still processing. Please check again later.")

                except requests.exceptions.RequestException as exc:
                    st.error("Could not communicate with the ClaimSphere AI backend.")
                    st.write("Exception type:", type(exc).__name__)
                    st.code(repr(exc))

                except Exception as exc:
                    st.error("An unexpected error occurred.")
                    st.code(repr(exc))
if st.session_state.get("claim_job_id"):
    saved_job_id = st.session_state["claim_job_id"]

    if st.button("Check Investigation Status"):
        try:
            status_response = requests.get(
                f"{API_URL}/claims/investigation-status/{saved_job_id}",
                timeout=30,
            )
            status_response.raise_for_status()
            current_status = status_response.json()["status"]

            if current_status == "completed":
                report_response = requests.get(
                    f"{API_URL}/claims/investigation-report/{saved_job_id}",
                    timeout=60,
                )
                report_response.raise_for_status()

                st.success("Investigation completed. Your report is ready!")

                st.download_button(
                    label="Download Investigation Report (PDF)",
                    data=report_response.content,
                    file_name="claimsphere_investigation_report.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                    key="saved_report_download",
                )
            elif current_status == "processing":
                st.info("Investigation is still processing. Check again later.")
            else:
                st.error("Investigation failed.")

        except requests.exceptions.RequestException as exc:
            st.error("Could not retrieve investigation status or report.")
            st.code(repr(exc))

st.write("Saved Job ID:", st.session_state.get("claim_job_id", "Not found"))