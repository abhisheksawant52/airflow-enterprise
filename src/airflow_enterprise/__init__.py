"""Shared helpers for the airflow-enterprise DAGs.

This package is intentionally free of Airflow imports so the helpers can be
unit-tested without an Airflow runtime and reused across DAGs.
"""

__version__ = "0.1.0"

__all__ = ["__version__"]
