
from datetime import date
from decimal import Decimal

from claimsphere_ai.database.connection import SessionLocal
from claimsphere_ai.database.models import (
    Customer,
    Vehicle,
    Policy,
    PolicyCoverage,
    PolicyExclusion,
)


def seed_database():
    session = SessionLocal()

    try:
        # 1. Customer
        customer = (
            session.query(Customer)
            .filter_by(full_name="Rahul Sharma")
            .first()
        )

        if customer is None:
            customer = Customer(
                full_name="Rahul Sharma",
                phone="9000000001",
                email="rahul.demo@example.com",
                address="Demo Address",
                city="Kolkata",
                state="West Bengal",
                pincode="700001",
            )
            session.add(customer)
            session.flush()

        # 2. Vehicle
        vehicle = (
            session.query(Vehicle)
            .filter_by(registration_number="WB12AB1234")
            .first()
        )

        if vehicle is None:
            vehicle = Vehicle(
                customer_id=customer.customer_id,
                registration_number="WB12AB1234",
                vehicle_type="Car",
                manufacturer="Maruti Suzuki",
                model="Swift",
                manufacturing_year=2022,
                fuel_type="Petrol",
            )
            session.add(vehicle)
            session.flush()

        # 3. Policy
        policy = (
            session.query(Policy)
            .filter_by(policy_number="POL-2026-10001")
            .first()
        )

        if policy is None:
            policy = Policy(
                policy_number="POL-2026-10001",
                customer_id=customer.customer_id,
                vehicle_id=vehicle.vehicle_id,
                insurer_name="Synthetic General Insurance Ltd.",
                policy_type="Comprehensive",
                start_date=date(2026, 1, 1),
                end_date=date(2026, 12, 31),
                sum_insured=Decimal("500000.00"),
                premium_amount=Decimal("15000.00"),
                policy_status="Active",
            )
            session.add(policy)
            session.flush()

        # 4. Coverages
        if not policy.coverages:
            session.add_all([
                PolicyCoverage(
                    policy_id=policy.policy_id,
                    coverage_name="Theft Protection",
                    coverage_limit=Decimal("500000.00"),
                    deductible=Decimal("0.00"),
                    description="Synthetic demo theft coverage.",
                ),
                PolicyCoverage(
                    policy_id=policy.policy_id,
                    coverage_name="Own Damage",
                    coverage_limit=Decimal("500000.00"),
                    deductible=Decimal("1000.00"),
                    description="Synthetic demo own damage coverage.",
                ),
            ])

        # 5. Exclusions
        if not policy.exclusions:
            session.add(
                PolicyExclusion(
                    policy_id=policy.policy_id,
                    exclusion_name="Wear and Tear",
                    description="Normal wear and tear is excluded.",
                )
            )

        session.commit()
        print("Sample database records created successfully!")

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


if __name__ == "__main__":
    seed_database()
