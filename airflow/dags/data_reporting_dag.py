import sys
from datetime import datetime

from airflow import DAG
from airflow.operators.python import PythonOperator


sys.path.insert(0, "/opt/airflow/project/src")

from airflow_reporting import generate_final_report


def run_reporting():
    print("Starting final project reporting...")
    generate_final_report()
    print("Final project report generated successfully!")


with DAG(
    dag_id="data_reporting_dag",
    start_date=datetime(2026, 12, 23),
    schedule=None,
    catchup=False,
    tags=["data-quality", "reporting"],
) as dag:

    reporting_task = PythonOperator(
        task_id="generate_final_report",
        python_callable=run_reporting
    )