import os
import sys
from datetime import datetime

import psycopg2

from airflow import DAG
from airflow.operators.python import PythonOperator


sys.path.insert(0, "/opt/airflow/project/src")

from airflow_migrate import migrate_data


EXPECTED_TABLES = 13


def run_safe_migration():

    # 1. Connect to PostgreSQL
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

        # 2. Check existing staging tables
        cursor.execute("""
            SELECT COUNT(*)
            FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_name LIKE 'stg_%'
        """)

        staging_count = cursor.fetchone()[0]

    finally:
        conn.close()

    print("Existing staging tables:", staging_count)

    # 3. Skip migration if all tables already exist
    if staging_count == EXPECTED_TABLES:
        print("All 13 staging tables already exist.")
        print("Migration skipped to protect existing data.")
        return

    # 4. Stop if only some staging tables exist
    if staging_count > 0:
        raise RuntimeError(
            "Partial staging tables detected. "
            "Migration stopped to protect existing data."
        )

    # 5. Run migration only if no staging tables exist
    print("No staging tables found. Starting migration...")
    migrate_data()

    print("Migration completed successfully!")


with DAG(
    dag_id="data_migration_dag",
    start_date=datetime(2026, 12, 23),
    schedule=None,
    catchup=False,
    tags=["data-quality", "migration"],
) as dag:

    migration_task = PythonOperator(
        task_id="safe_migration",
        python_callable=run_safe_migration
    )