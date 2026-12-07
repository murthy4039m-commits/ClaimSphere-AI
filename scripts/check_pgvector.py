from sqlalchemy import text
from claimsphere_ai.database.connection import engine

with engine.connect() as conn:
    version = conn.execute(text("SELECT version()")).scalar()
    available = conn.execute(text("SELECT EXISTS (SELECT 1 FROM pg_available_extensions WHERE name = 'vector')")).scalar()

    print("PostgreSQL:", version)
    print("pgvector available:", available)