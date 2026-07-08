# Airflow Enterprise

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/abhisheksawant52/airflow-enterprise/actions/workflows/ci.yml/badge.svg)](https://github.com/abhisheksawant52/airflow-enterprise/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![Airflow](https://img.shields.io/badge/apache%20airflow-2.9-017CEE.svg)](https://airflow.apache.org/)
[![Docker](https://img.shields.io/badge/docker-compose-2496ED.svg)](https://docs.docker.com/compose/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A production-ready **Apache Airflow** deployment with example ETL,
data-quality, and maintenance DAGs — plus everything needed to run it locally
with Docker Compose or in Kubernetes via Helm and Terraform.

## Overview

Airflow is easy to start and hard to operate well. This repository is an
opinionated, enterprise-grade scaffold that pairs realistic example pipelines
with the deployment and testing scaffolding teams actually need: reproducible
local dev, Kubernetes deployment, DAG-integrity tests, linting, and CI.

It targets data and platform engineers who want a house style for authoring
DAGs — explicit owners, tags, retries, SLAs, and `catchup=False` — enforced in
code review and in CI rather than left to convention.

## Architecture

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

Components:

- **Scheduler** — parses DAGs, evaluates dependencies, and queues task instances.
- **Webserver** — UI and REST API for triggering and monitoring runs.
- **Workers / Triggerer** — execute tasks and deferrable operators.
- **Metadata DB (PostgreSQL)** — state, XComs, connections, variables.
- **Broker (Redis)** — task queue, present only with `CeleryExecutor`.

See [architecture/architecture.md](architecture/architecture.md) for detail.

## Features

- Three example DAGs: an ETL pipeline with branching, a data-quality suite, and
  a TaskFlow maintenance job.
- Reusable, Airflow-free helpers (`airflow_enterprise`) that are unit-tested.
- DAG conventions (owner, tags, retries, SLA, `catchup=False`) enforced by a
  `DagBag` integrity test.
- One-command local stack with Docker Compose (webserver, scheduler, triggerer,
  Postgres).
- Kubernetes deployment via a Helm umbrella chart and Terraform `helm_release`.
- Open-source hygiene: CI, pre-commit, issue/PR templates, CODEOWNERS,
  Dependabot, and security policy.

## Tech Stack

Apache Airflow 2.9 · Python 3.11+ · Docker Compose · Helm · Terraform ·
PostgreSQL · pytest · ruff · black · GitHub Actions

## Getting Started

### Prerequisites

- Docker + Docker Compose (for the local stack)
- Python 3.11 or newer (for tests and linting)

### Run locally

```bash
cp .env.example .env          # set a Fernet key and admin password
docker compose up airflow-init
docker compose up -d
open http://localhost:8080    # login with _AIRFLOW_WWW_USER_* from .env
```

### Develop and test

```bash
python -m venv .venv && source .venv/bin/activate
make install                  # pip install -e .[dev] (includes Airflow)
make lint                     # ruff + black
make dags                     # byte-compile every DAG
make test                     # unit tests + DagBag import checks
```

List the loaded DAGs from inside the scheduler container:

```bash
docker compose exec airflow-scheduler airflow dags list
```

## Project Structure

```
.
├── src/
│   ├── airflow_enterprise/   # reusable, Airflow-free helpers (unit-tested)
│   │   └── quality.py        # row-count / null-rate / freshness checks
│   └── dags/                 # DAG definitions (bind-mounted into Airflow)
│       ├── etl_pipeline.py           # enterprise_etl_pipeline
│       ├── data_quality_check.py     # data_quality_checks
│       └── maintenance_cleanup.py    # maintenance_cleanup (TaskFlow)
├── tests/                    # DagBag integrity + helper unit tests
├── helm/                     # umbrella chart over the official Airflow chart
├── terraform/                # Kubernetes deploy via helm_release
├── config/airflow.cfg        # reference configuration snippet
├── docs/                     # deployment, DAGs, runbook
├── docker-compose.yml        # local dev stack
├── pyproject.toml            # package + tooling config
└── .github/workflows/ci.yml  # lint, test, DAG validation
```

## Configuration

Airflow settings use `AIRFLOW__<SECTION>__<KEY>` environment variables. Copy
[`.env.example`](.env.example) to `.env` and set at least the Fernet key and
admin password.

| Variable                                | Default                         | Description                              |
| --------------------------------------- | ------------------------------- | ---------------------------------------- |
| `AIRFLOW__CORE__EXECUTOR`               | `LocalExecutor`                 | Executor: Local, Celery, or Kubernetes.  |
| `AIRFLOW__CORE__FERNET_KEY`             | _(empty)_                       | Key encrypting connections/variables.    |
| `AIRFLOW__DATABASE__SQL_ALCHEMY_CONN`   | `postgresql+psycopg2://…`       | Metadata database connection string.     |
| `AIRFLOW_UID`                           | `50000`                         | Host UID owning mounted volumes.         |
| `_AIRFLOW_WWW_USER_PASSWORD`            | `change-me`                     | Bootstrap admin web password.            |

## Deployment

- **Local** — Docker Compose (above).
- **Kubernetes** — Terraform (`cd terraform && terraform apply`) or the Helm
  umbrella chart (`helm dependency update helm && helm upgrade --install …`).

Full instructions in [docs/deployment.md](docs/deployment.md).

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and our
[Code of Conduct](CODE_OF_CONDUCT.md).

## Security

Please report vulnerabilities as described in [SECURITY.md](SECURITY.md).

## License

Released under the [MIT License](LICENSE).
