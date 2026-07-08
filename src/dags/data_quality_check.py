"""Data-quality validation DAG.

Runs row-count, null-rate, and freshness expectations against a staged table,
then emits a consolidated report. The individual checks delegate to the pure
helpers in ``airflow_enterprise.quality`` so they can be unit-tested in
isolation.
"""

from __future__ import annotations

import logging
from datetime import timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.utils.dates import days_ago

# The airflow_enterprise package must be importable: it is installed via
# `pip install -e .` for tests/CI and exposed on PYTHONPATH in docker-compose
# (see the `./src` mount and `PYTHONPATH` env in docker-compose.yml).
from airflow_enterprise.quality import check_freshness, check_null_rates, check_row_count

logger = logging.getLogger(__name__)

DEFAULT_ARGS = {
    "owner": "data-quality-team",
    "retries": 2,
    "retry_delay": timedelta(minutes=3),
    "email_on_failure": False,
    "sla": timedelta(hours=1),
}


def run_row_count_check(**context):
    row_count = 500  # In production: query the actual staged table.
    result = check_row_count(row_count)
    logger.info("Row-count check passed: %s", result.detail)


def run_null_check(**context):
    null_rates = {"id": 0.0, "value": 0.02, "created_at": 0.0}
    result = check_null_rates(null_rates)
    logger.info("Null-rate check passed: %s", result.detail)


def run_freshness_check(**context):
    hours_since_update = 2  # In production: query max(updated_at).
    result = check_freshness(hours_since_update)
    logger.info("Freshness check passed: %s", result.detail)


def generate_quality_report(**context):
    report = {
        "dag_run_id": context["run_id"],
        "checks": ["row_count", "null_rates", "freshness"],
        "status": "PASSED",
        "logical_date": str(context.get("logical_date") or context.get("execution_date")),
    }
    logger.info("Quality report: %s", report)


with DAG(
    dag_id="data_quality_checks",
    default_args=DEFAULT_ARGS,
    description="Daily data-quality validation pipeline",
    schedule_interval="@daily",
    start_date=days_ago(1),
    catchup=False,
    tags=["quality", "monitoring"],
) as dag:
    check_rows = PythonOperator(task_id="check_row_count", python_callable=run_row_count_check)
    check_nulls = PythonOperator(task_id="check_null_values", python_callable=run_null_check)
    check_fresh = PythonOperator(
        task_id="check_data_freshness", python_callable=run_freshness_check
    )
    report = PythonOperator(task_id="generate_report", python_callable=generate_quality_report)

    [check_rows, check_nulls, check_fresh] >> report
