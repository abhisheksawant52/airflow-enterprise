# Operations Runbook

Day-2 operations for the airflow-enterprise deployment.

## Health checks

- **Webserver**: `GET /health` (compose maps `http://localhost:8080/health`).
- **Scheduler**: `GET :8974/health` (used by the compose healthcheck).
- **Database**: `pg_isready -U airflow`.

## Common incidents

### DAGs not appearing in the UI

1. Confirm the file is under `src/dags/` and imports cleanly:
   `make dags` (byte-compile) then `pytest tests/test_dag_integrity.py`.
2. Check the scheduler logs: `docker compose logs airflow-scheduler`.
3. Verify `AIRFLOW__CORE__DAGS_FOLDER` points at the mounted `dags` volume.

### Tasks stuck in `queued`

- Ensure a scheduler (and workers, for Celery/Kubernetes executors) is running.
- Inspect `Admin -> Pools`; a full pool blocks scheduling.

### Task failures

- Read task logs from the UI (Grid view -> task -> Logs) or under `./logs/`.
- Failed tasks retry per `default_args` (`retries`, exponential backoff).

## Routine maintenance

- The `maintenance_cleanup` DAG purges stale logs/XComs weekly.
- Rotate the Fernet key and admin password; never commit secrets (`.env` is
  git-ignored — see `.env.example`).

## Backup & restore

- Back up the metadata database (`airflow` Postgres) regularly.
- DAG code is version-controlled here; redeploy from git to recover.
