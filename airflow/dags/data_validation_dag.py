import os
import sqlite3
from pathlib import Path
from datetime import datetime

import psycopg2

from airflow import DAG
from airflow.operators.python import PythonOperator


PROJECT_PATH = Path("/opt/airflow/project")


def validate_project():

    # 1. Check SQLite database
    sqlite_path = (
        PROJECT_PATH
        / "dataset_generator"
        / "outputs"
        / "latest"
        / "salesforce.db"
    )

    if not sqlite_path.exists():
        raise FileNotFoundError("SQLite database not found")

    # 2. Check SQLite tables
    with sqlite3.connect(sqlite_path) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
        tables = cursor.fetchall()

    if not tables:
        raise ValueError("No tables found in SQLite database")

    print("SQLite validation successful")
    print("SQLite tables:", len(tables))

    # 3. Check PostgreSQL connection
    conn = psycopg2.connect(
        host="host.docker.internal",
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        connect_timeout=10
    )

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT current_database()")
        print("PostgreSQL database:", cursor.fetchone()[0])
    finally:
        conn.close()

    print("Project validation completed successfully!")


with DAG(
    dag_id="data_validation_dag",
    start_date=datetime(2026, 12, 23),
    schedule=None,
    catchup=False,
    tags=["data-quality", "validation"],
) as dag:

    validate_task = PythonOperator(
        task_id="validate_project",
        python_callable=validate_project
    )