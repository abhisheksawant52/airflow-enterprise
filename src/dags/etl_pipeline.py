"""Enterprise ETL pipeline DAG.

Demonstrates production Airflow patterns: task branching, retries with
exponential backoff, SLAs, tags, and ``catchup=False``. The transform step is
skipped in favour of an alerting branch when too much invalid data arrives.
"""

from __future__ import annotations

import logging
import random
from datetime import timedelta

from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import BranchPythonOperator, PythonOperator
from airflow.utils.dates import days_ago

logger = logging.getLogger(__name__)

DEFAULT_ARGS = {
    "owner": "data-team",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 3,
    "retry_delay": timedelta(minutes=5),
    "retry_exponential_backoff": True,
    "sla": timedelta(hours=2),
}

INVALID_RATIO_THRESHOLD = 0.1


def extract_data(**context):
    """Pull raw records from source systems and stage them via XCom."""
    logger.info("Extracting data from source systems...")
    records = [{"id": i, "value": random.uniform(1, 100)} for i in range(100)]
    context["ti"].xcom_push(key="raw_records", value=records)
    logger.info("Extracted %d records", len(records))
    return len(records)


def validate_data(**context):
    """Branch to invalid-data handling when too many records are invalid."""
    records = context["ti"].xcom_pull(key="raw_records", task_ids="extract")
    if not records:
        raise ValueError("No records extracted")
    invalid = [r for r in records if r["value"] < 0]
    if len(invalid) > len(records) * INVALID_RATIO_THRESHOLD:
        return "handle_invalid_data"
    return "transform_data"


def transform_data(**context):
    """Apply business transformations and stage the results."""
    records = context["ti"].xcom_pull(key="raw_records", task_ids="extract")
    transformed = [
        {"id": r["id"], "value": round(r["value"] * 1.1, 2), "processed": True} for r in records
    ]
    context["ti"].xcom_push(key="transformed_records", value=transformed)
    logger.info("Transformed %d records", len(transformed))


def load_data(**context):
    """Load transformed records into the target warehouse."""
    records = context["ti"].xcom_pull(key="transformed_records", task_ids="transform_data")
    logger.info("Loading %d records to data warehouse...", len(records))
    # In production: insert into database / data warehouse here.
    logger.info("Load complete")


def handle_invalid(**context):
    """Alert the on-call team when invalid data rates spike."""
    logger.warning("High rate of invalid data detected - alerting team")


with DAG(
    dag_id="enterprise_etl_pipeline",
    default_args=DEFAULT_ARGS,
    description="Production ETL pipeline with branching and retries",
    schedule_interval="@daily",
    start_date=days_ago(1),
    catchup=False,
    tags=["etl", "production"],
    max_active_runs=1,
) as dag:
    start = EmptyOperator(task_id="start")
    extract = PythonOperator(task_id="extract", python_callable=extract_data)
    validate = BranchPythonOperator(task_id="validate", python_callable=validate_data)
    transform = PythonOperator(task_id="transform_data", python_callable=transform_data)
    load = PythonOperator(task_id="load_data", python_callable=load_data)
    invalid_handler = PythonOperator(task_id="handle_invalid_data", python_callable=handle_invalid)
    end = EmptyOperator(task_id="end", trigger_rule="none_failed_min_one_success")

    start >> extract >> validate >> [transform, invalid_handler]
    transform >> load >> end
    invalid_handler >> end
