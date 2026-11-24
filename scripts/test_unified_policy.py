
from datetime import date

from claimsphere_ai.database.connection import SessionLocal
from claimsphere_ai.services.policy_service import verify_policy


session = SessionLocal()

try:
    result = verify_policy(
        session=session,
        policy_number="POL-2026-10001",
        accident_date=date(2026, 6, 15),
    )

    print("\n===== CLAIMSPHERE POLICY VERIFICATION =====")

    print("Policy Found:", result.policy_found)
    print("Policy Number:", result.policy_number)
    print("Customer:", result.customer_name)
    print("Vehicle:", result.vehicle_registration)
    print("Insurer:", result.insurer_name)
    print("Policy Type:", result.policy_type)

    print("\nAccident Date:", result.accident_date)
    print("Policy Valid:", result.policy_valid_on_accident_date)
    print("Message:", result.verification_message)

    print("\nSum Insured: ₹", result.sum_insured)

    print("\nCOVERAGES")
    for item in result.coverages:
        print(
            f"- {item.coverage_name}: "
            f"Limit ₹{item.coverage_limit}, "
            f"Deductible ₹{item.deductible}"
        )

    print("\nEXCLUSIONS")
    for item in result.exclusions:
        print(f"- {item.exclusion_name}: {item.description}")

finally:
    session.close()
