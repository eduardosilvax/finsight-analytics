"""
FinSight Analytics - Daily ETL DAG

Airflow DAG for daily data processing and transformation.
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator
from airflow.providers.postgres.operators.postgres import PostgresOperator


# Default arguments
default_args = {
    "owner": "finsight",
    "depends_on_past": False,
    "email": ["data-team@finsight.com"],
    "email_on_failure": True,
    "email_on_retry": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

# DAG definition
with DAG(
    dag_id="finsight_daily_etl",
    default_args=default_args,
    description="Daily ETL pipeline for FinSight Analytics",
    schedule_interval="0 6 * * *",  # 6 AM daily
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=["etl", "daily", "production"],
    doc_md="""
    # FinSight Daily ETL

    This DAG runs the daily data transformation pipeline:
    1. Data quality checks on source tables
    2. dbt run for all models
    3. dbt test for data validation
    4. Metrics aggregation
    5. Notification on completion

    ## Schedule
    Runs daily at 6 AM UTC.

    ## Owner
    Data Engineering Team
    """,
) as dag:

    # Task 1: Health check
    health_check = PostgresOperator(
        task_id="health_check",
        postgres_conn_id="finsight_postgres",
        sql="SELECT 1;",
        doc_md="Verify database connectivity before running ETL",
    )

    # Task 2: Run dbt models
    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command="""
            cd /opt/airflow/dbt && \
            dbt run --profiles-dir . --target prod
        """,
        doc_md="Run all dbt models in production",
    )

    # Task 3: Run dbt tests
    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command="""
            cd /opt/airflow/dbt && \
            dbt test --profiles-dir . --target prod
        """,
        doc_md="Run dbt tests to validate data quality",
    )

    # Task 4: Generate dbt docs
    dbt_docs = BashOperator(
        task_id="dbt_docs_generate",
        bash_command="""
            cd /opt/airflow/dbt && \
            dbt docs generate --profiles-dir . --target prod
        """,
        doc_md="Generate updated dbt documentation",
    )

    def aggregate_daily_metrics(**context):
        """Aggregate daily metrics for reporting."""
        execution_date = context["ds"]
        print(f"Aggregating metrics for {execution_date}")

        # TODO: Implement actual metrics aggregation
        # metrics = calculate_daily_metrics(execution_date)
        # store_metrics(metrics)

        return {"status": "success", "date": execution_date}

    # Task 5: Aggregate metrics
    aggregate_metrics = PythonOperator(
        task_id="aggregate_daily_metrics",
        python_callable=aggregate_daily_metrics,
        doc_md="Calculate and store daily business metrics",
    )

    def send_completion_notification(**context):
        """Send notification on DAG completion."""
        ti = context["ti"]
        execution_date = context["ds"]

        print(f"ETL completed successfully for {execution_date}")

        # TODO: Send Slack/email notification
        # notify_team(f"Daily ETL completed for {execution_date}")

        return "Notification sent"

    # Task 6: Send notification
    notify_completion = PythonOperator(
        task_id="notify_completion",
        python_callable=send_completion_notification,
        doc_md="Send completion notification to data team",
    )

    # Define task dependencies
    health_check >> dbt_run >> dbt_test >> dbt_docs >> aggregate_metrics >> notify_completion
