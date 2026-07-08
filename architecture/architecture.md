# Architecture — airflow-enterprise

Apache Airflow orchestrates the example pipelines. Authoring is decoupled from
execution: DAG authors commit Python to `src/dags/`, and the scheduler,
workers/triggerer, webserver, metadata database, and message broker (when using
CeleryExecutor) cooperate to run them.

```mermaid
flowchart LR
    subgraph Authoring
        DAGS[DAGs in src/dags]
    end
    subgraph "Airflow control plane"
        SCHED[Scheduler]
        WEB[Webserver / UI]
        TRIG[Triggerer]
        WORK[Workers]
    end
    DB[(Metadata DB - Postgres)]
    BROKER[[Broker - Redis / Celery]]
    TARGETS[(Warehouse / object store)]

    DAGS --> SCHED
    SCHED <--> DB
    WEB <--> DB
    SCHED --> BROKER --> WORK
    TRIG <--> DB
    WORK --> TARGETS
    WEB -. monitors .-> WORK
```

## Components

- **Scheduler** — parses DAGs, evaluates schedules and dependencies, and queues
  task instances.
- **Webserver** — Flask UI + REST API for triggering, monitoring, and log access.
- **Workers** — execute task instances. With `LocalExecutor` (local dev) tasks
  run in scheduler subprocesses; with `Celery`/`Kubernetes` executors they run in
  dedicated workers/pods.
- **Triggerer** — runs asyncio-based deferrable operators efficiently.
- **Metadata database (PostgreSQL)** — source of truth for DAG/task state, XCom,
  connections, and variables.
- **Broker (Redis)** — task queue, only present with `CeleryExecutor`.

## Executors

- **Local dev** — `LocalExecutor` via `docker-compose.yml` (no broker).
- **Production** — `KubernetesExecutor` (per-task pods) via the Helm chart or
  Terraform `helm_release`. Switch with `AIRFLOW__CORE__EXECUTOR`.

## Example pipelines

- `enterprise_etl_pipeline` — extract → validate (branch) → transform → load.
- `data_quality_checks` — row-count, null-rate, and freshness expectations.
- `maintenance_cleanup` — weekly housekeeping (logs, XComs, staging).
