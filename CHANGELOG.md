# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-07-08

### Added

- Reusable, Airflow-free data-quality helpers (`airflow_enterprise.quality`)
  covered by unit tests.
- `maintenance_cleanup` TaskFlow DAG for weekly housekeeping, alongside the
  existing ETL and data-quality DAGs.
- DagBag integrity test enforcing DAG conventions (owner, tags, retries, SLA,
  `catchup=False`).
- `pyproject.toml` with ruff/black/pytest config and a pinned
  `requirements.txt` with an Airflow constraints note.
- Umbrella Helm chart (`Chart.yaml` + `values.yaml`) over the official Airflow
  chart, `config/airflow.cfg` reference snippet, and `.env.example`.
- Documentation: rewritten README with architecture diagram, plus
  `docs/deployment.md`, `docs/dags.md`, and an operations runbook.
- Open-source hygiene: MIT LICENSE, CONTRIBUTING, SECURITY, CODE_OF_CONDUCT,
  CI workflow, pre-commit hooks, issue/PR templates, CODEOWNERS, and Dependabot.

### Changed

- Extended and cleaned the existing `enterprise_etl_pipeline` and
  `data_quality_checks` DAGs (SLAs, tidy imports, shared helpers) and hardened
  the Docker Compose stack (triggerer, healthchecks, env-file wiring).

### Removed

- Incoherent leftover stubs: top-level `src/main.py`, the placeholder
  `kubernetes/` deployment, and the empty `ansible/` playbook.
