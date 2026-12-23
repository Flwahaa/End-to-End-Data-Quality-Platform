import sys
from datetime import datetime

from airflow import DAG
from airflow.operators.python import PythonOperator

sys.path.insert(0, "/opt/airflow/project/src")

from airflow_analytics import run_anomaly_analysis


with DAG(
    dag_id="data_analytics_dag",
    description="Anomaly detection and opportunity analytics",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    tags=["analytics", "anomaly-detection"],
) as dag:

    run_anomaly_detection = PythonOperator(
        task_id="run_anomaly_detection",
        python_callable=run_anomaly_analysis,
    )