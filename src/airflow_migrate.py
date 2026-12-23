import os
import sqlite3
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, inspect
from sqlalchemy.engine import URL


def migrate_data():

    # 1. Project path
    project_path = Path(__file__).resolve().parent.parent

    # 2. SQLite database
    sqlite_path = (
        project_path
        / "dataset_generator"
        / "outputs"
        / "latest"
        / "salesforce.db"
    )

    if not sqlite_path.exists():
        raise FileNotFoundError("SQLite database not found")

    # 3. PostgreSQL connection
    db_url = URL.create(
        "postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "host.docker.internal"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME")
    )

    engine = create_engine(db_url)

    try:

        # 4. Check existing staging tables
        inspector = inspect(engine)

        existing_tables = [
            table for table in inspector.get_table_names(schema="public")
            if table.startswith("stg_")
        ]

        if existing_tables:
            raise ValueError(
                "Staging tables already exist. "
                "Migration stopped to protect existing data."
            )

        # 5. Read SQLite and migrate tables
        with sqlite3.connect(sqlite_path) as sqlite_conn:

            tables = pd.read_sql(
                "SELECT name FROM sqlite_master WHERE type='table'",
                sqlite_conn
            )

            for table in tables["name"]:

                df = pd.read_sql(
                    f'SELECT * FROM "{table}"',
                    sqlite_conn
                )

                staging_table = f"stg_{table.lower()}"

                df.to_sql(
                    staging_table,
                    engine,
                    if_exists="fail",
                    index=False
                )

                print(
                    f"Loaded {table} into {staging_table}"
                )

        print("Staging migration completed successfully!")

    finally:
        engine.dispose()