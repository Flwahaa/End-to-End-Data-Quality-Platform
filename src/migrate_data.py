import os
import sqlite3
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL

# Project paths
project_path = Path(__file__).resolve().parent.parent

sqlite_path = (
    project_path
    / "dataset_generator"
    / "outputs"
    / "latest"
    / "salesforce.db"
)

# Load environment variables
load_dotenv(project_path / ".env")

password = os.getenv("DB_PASSWORD")

if not password:
    raise ValueError("Database password is missing in .env")

# Connect to SQLite
sqlite_conn = sqlite3.connect(sqlite_path)

# Connect to PostgreSQL
database_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER", "postgres"),
    password=password,
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME", "data_quality_db")
)

engine = create_engine(database_url)

try:
    tables = pd.read_sql(
        "SELECT name FROM sqlite_master WHERE type='table'",
        sqlite_conn
    )

    for table in tables["name"]:
        df = pd.read_sql(f'SELECT * FROM "{table}"', sqlite_conn)

        df.to_sql(
            table.lower(),
            engine,
            if_exists="replace",
            index=False
        )

        print(f"Transferred {table}: {len(df)} rows")

    print("Data migration completed!")

finally:
    sqlite_conn.close()
    engine.dispose()