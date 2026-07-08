"""Maintenance / housekeeping DAG (TaskFlow API).

Weekly cleanup of stale task logs, expired XComs, and orphaned staging files.
Written with the TaskFlow ``@task`` API to show the modern, dependency-by-data
style alongside the classic-operator ETL and data-quality DAGs.
"""

from __future__ import annotations

import logging
from datetime import timedelta

from airflow.decorators import dag, task
from airflow.utils.dates import days_ago

logger = logging.getLogger(__name__)

DEFAULT_ARGS = {
    "owner": "platform-team",
    "retries": 1,
    "retry_delay": timedelta(minutes=10),
    "email_on_failure": False,
    "sla": timedelta(hours=3),
}

LOG_RETENTION_DAYS = 30
XCOM_RETENTION_DAYS = 14


@dag(
    dag_id="maintenance_cleanup",
    default_args=DEFAULT_ARGS,
    description="Weekly cleanup of stale logs, XComs, and staging files",
    schedule_interval="@weekly",
    start_date=days_ago(1),
    catchup=False,
    tags=["maintenance", "platform"],
    max_active_runs=1,
)
def maintenance_cleanup():
    @task
    def purge_task_logs(retention_days: int = LOG_RETENTION_DAYS) -> int:
        """Delete task logs older than the retention window."""
        logger.info("Purging task logs older than %d days", retention_days)
        purged = 128  # In production: remove files under the logs volume.
        return purged

    @task
    def purge_expired_xcoms(retention_days: int = XCOM_RETENTION_DAYS) -> int:
        """Delete XCom rows older than the retention window."""
        logger.info("Purging XComs older than %d days", retention_days)
        purged = 342  # In production: DELETE FROM xcom WHERE timestamp < cutoff.
        return purged

    @task
    def clean_staging_area() -> int:
        """Remove orphaned staging artefacts left by failed runs."""
        logger.info("Cleaning orphaned staging files")
        removed = 17  # In production: sweep the object-store staging prefix.
        return removed

    @task
    def report(logs_purged: int, xcoms_purged: int, files_removed: int) -> None:
        """Log a consolidated summary of the maintenance run."""
        logger.info(
            "Maintenance complete: %d logs, %d xcoms, %d staging files removed",
            logs_purged,
            xcoms_purged,
            files_removed,
        )

    report(purge_task_logs(), purge_expired_xcoms(), clean_staging_area())


dag = maintenance_cleanup()
