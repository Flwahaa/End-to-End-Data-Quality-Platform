from datetime import datetime

from airflow import DAG
from airflow.operators.trigger_dagrun import TriggerDagRunOperator


with DAG(
    dag_id="end_to_end_data_quality_pipeline",
    start_date=datetime(2026, 12, 23),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    tags=["data-quality", "end-to-end", "orchestration"],
) as dag:

    validation = TriggerDagRunOperator(
        task_id="run_validation",
        trigger_dag_id="data_validation_dag",
        wait_for_completion=True,
        allowed_states=["success"],
        failed_states=["failed"],
        poke_interval=10,
    )

    migration = TriggerDagRunOperator(
        task_id="run_migration",
        trigger_dag_id="data_migration_dag",
        wait_for_completion=True,
        allowed_states=["success"],
        failed_states=["failed"],
        poke_interval=10,
    )

    cleaning = TriggerDagRunOperator(
        task_id="run_cleaning",
        trigger_dag_id="data_cleaning_dag",
        wait_for_completion=True,
        allowed_states=["success"],
        failed_states=["failed"],
        poke_interval=10,
    )

    quality = TriggerDagRunOperator(
        task_id="run_quality",
        trigger_dag_id="data_quality_dag",
        wait_for_completion=True,
        allowed_states=["success"],
        failed_states=["failed"],
        poke_interval=10,
    )

    analytics = TriggerDagRunOperator(
        task_id="run_analytics",
        trigger_dag_id="data_analytics_dag",
        wait_for_completion=True,
        allowed_states=["success"],
        failed_states=["failed"],
        poke_interval=10,
    )

    reporting = TriggerDagRunOperator(
        task_id="run_reporting",
        trigger_dag_id="data_reporting_dag",
        wait_for_completion=True,
        allowed_states=["success"],
        failed_states=["failed"],
        poke_interval=10,
    )

    validation >> migration >> cleaning >> quality >> analytics >> reporting