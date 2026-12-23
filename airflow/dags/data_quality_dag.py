import sys
from datetime import datetime

from airflow import DAG
from airflow.operators.python import PythonOperator


sys.path.insert(0, "/opt/airflow/project/src")

from airflow_quality import run_quality_checks


def run_quality():
    print("Starting data quality checks...")
    run_quality_checks()
    print("Data quality checks completed successfully!")


with DAG(
    dag_id="data_quality_dag",
    start_date=datetime(2026, 12, 23),
    schedule=None,
    catchup=False,
    tags=["data-quality", "quality-checks"],
) as dag:

    quality_task = PythonOperator(
        task_id="run_quality_checks",
        python_callable=run_quality
    )