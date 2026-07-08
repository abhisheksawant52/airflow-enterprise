"""DAG-integrity tests.

Loads the project's DAG folder with Airflow's ``DagBag`` and asserts that every
DAG imports cleanly and carries the metadata we require of every production
DAG: a non-default owner, at least one tag, and ``catchup`` disabled.

Requires Apache Airflow at runtime (installed via ``pip install -e .[dev]``).
"""

from __future__ import annotations

import os

import pytest

from airflow.models import DagBag

DAGS_DIR = os.path.join(os.path.dirname(__file__), "..", "src", "dags")

EXPECTED_DAG_IDS = {
    "enterprise_etl_pipeline",
    "data_quality_checks",
    "maintenance_cleanup",
}


@pytest.fixture(scope="module")
def dagbag() -> DagBag:
    return DagBag(dag_folder=DAGS_DIR, include_examples=False)


def test_no_import_errors(dagbag: DagBag) -> None:
    assert not dagbag.import_errors, f"DAG import errors: {dagbag.import_errors}"


def test_expected_dags_present(dagbag: DagBag) -> None:
    missing = EXPECTED_DAG_IDS - set(dagbag.dag_ids)
    assert not missing, f"missing DAGs: {missing}"


def test_dags_have_required_metadata(dagbag: DagBag) -> None:
    for dag_id in EXPECTED_DAG_IDS:
        dag = dagbag.get_dag(dag_id)
        assert dag is not None, f"{dag_id} not loaded"
        assert dag.tags, f"{dag_id} has no tags"
        owner = dag.default_args.get("owner") or dag.owner
        assert owner and owner != "airflow", f"{dag_id} has no explicit owner"
        assert dag.catchup is False, f"{dag_id} must set catchup=False"
