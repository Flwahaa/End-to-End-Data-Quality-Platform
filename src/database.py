import os
import psycopg2
from dotenv import load_dotenv
from pathlib import Path

project_path = Path(__file__).resolve().parent.parent
load_dotenv(project_path / ".env")


def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME", "data_quality_db"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD"),
        port=os.getenv("DB_PORT", "5432")
    )


if __name__ == "__main__":
    try:
        conn = get_connection()
        print("Connected to PostgreSQL successfully!")
        conn.close()

    except Exception as error:
        print("Connection failed:", error)