# DAGs

All DAGs live in `src/dags/`. Reusable, Airflow-free logic lives in the
`airflow_enterprise` package (`src/airflow_enterprise/`) so it can be unit-tested
without a running scheduler.

## Conventions

Every DAG in this repository:

- sets an explicit `owner` in `default_args` (not the `airflow` default);
- declares `tags` for discoverability and filtering in the UI;
- sets `catchup=False` to avoid backfill storms on first deploy;
- configures `retries`, `retry_delay`, and an `sla`.

These invariants are enforced by `tests/test_dag_integrity.py`.

## Included DAGs

| DAG id                    | Schedule   | Tags                    | Purpose                                   |
| ------------------------- | ---------- | ----------------------- | ----------------------------------------- |
| `enterprise_etl_pipeline` | `@daily`   | `etl`, `production`     | Extract → validate (branch) → transform → load |
| `data_quality_checks`     | `@daily`   | `quality`, `monitoring` | Row-count, null-rate, freshness checks    |
| `maintenance_cleanup`     | `@weekly`  | `maintenance`, `platform` | Purge stale logs, XComs, staging files  |

`maintenance_cleanup` uses the TaskFlow (`@task`) API; the other two use classic
operators with `BranchPythonOperator` for conditional flow.

## Adding a DAG

1. Add a `.py` file under `src/dags/` following the conventions above.
2. Put shared, testable logic in `src/airflow_enterprise/` and import it.
3. Register the new `dag_id` in `EXPECTED_DAG_IDS` in
   `tests/test_dag_integrity.py`.
4. Validate: `make dags` then `pytest`.

## Testing

```bash
make install          # pip install -e .[dev] (includes Airflow)
pytest                # unit tests + DagBag import checks
```
