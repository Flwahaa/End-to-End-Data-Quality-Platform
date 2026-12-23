import sys
from datetime import datetime

from airflow import DAG
from airflow.operators.python import PythonOperator


sys.path.insert(0, "/opt/airflow/project/src")

from airflow_cleaning import clean_staging_data


def run_cleaning():
    print("Starting data cleaning...")
    clean_staging_data()
    print("Data cleaning completed successfully!")


with DAG(
    dag_id="data_cleaning_dag",
    start_date=datetime(2026, 12, 23),
    schedule=None,
    catchup=False,
    tags=["data-quality", "cleaning"],
) as dag:

    cleaning_task = PythonOperator(
        task_id="clean_staging_data",
        python_callable=run_cleaning
    )