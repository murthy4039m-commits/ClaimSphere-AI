
from sqlalchemy import text
from claimsphere_ai.database.connection import engine

try:
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database();")
        )
        print("Connected database:", result.scalar())
        print("PostgreSQL connection successful!")

except Exception as error:
    print("Database connection failed:", error)

finally:
    engine.dispose()
