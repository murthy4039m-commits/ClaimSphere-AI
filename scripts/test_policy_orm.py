
from claimsphere_ai.database.connection import SessionLocal
from claimsphere_ai.database.models import Policy

session = SessionLocal()

try:
    policies = session.query(Policy).all()

    for policy in policies:
        print("\nPolicy:", policy.policy_number)
        print("Customer:", policy.customer.full_name)
        print("Vehicle:", policy.vehicle.registration_number)
        print("Policy Type:", policy.policy_type)
        print("Sum Insured:", policy.sum_insured)

        print("Coverages:")
        for coverage in policy.coverages:
            print(
                f"  - {coverage.coverage_name}: "
                f"₹{coverage.coverage_limit}"
            )

        print("Exclusions:")
        for exclusion in policy.exclusions:
            print(f"  - {exclusion.exclusion_name}")

finally:
    session.close()
