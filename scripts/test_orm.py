
from claimsphere_ai.database.connection import SessionLocal
from claimsphere_ai.database.models import Customer

session = SessionLocal()

try:
    customers = session.query(Customer).all()

    for customer in customers:
        print(f"Customer: {customer.full_name}")

        for vehicle in customer.vehicles:
            print(
                f"  Vehicle: {vehicle.registration_number} "
                f"| {vehicle.manufacturer} {vehicle.model}"
            )

finally:
    session.close()
