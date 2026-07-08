"""Reusable data-quality check helpers.

Pure functions with no Airflow dependency so they can be composed inside DAG
tasks and covered by fast unit tests. Each check raises ``DataQualityError``
on failure and returns a small result dict on success.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass


class DataQualityError(AssertionError):
    """Raised when a data-quality expectation is not met."""


@dataclass(frozen=True)
class CheckResult:
    """Outcome of a single data-quality check."""

    name: str
    passed: bool
    detail: str


def check_row_count(row_count: int, *, minimum: int = 1, maximum: int = 1_000_000) -> CheckResult:
    """Assert a table's row count is within an expected range."""
    if row_count < minimum:
        raise DataQualityError(f"row_count {row_count} below minimum {minimum}")
    if row_count > maximum:
        raise DataQualityError(f"row_count {row_count} above maximum {maximum}")
    return CheckResult("row_count", True, f"{row_count} rows within [{minimum}, {maximum}]")


def check_null_rates(null_rates: Mapping[str, float], *, threshold: float = 0.05) -> CheckResult:
    """Assert every column's null rate stays under ``threshold``."""
    offenders = {col: rate for col, rate in null_rates.items() if rate >= threshold}
    if offenders:
        detail = ", ".join(f"{col}={rate:.1%}" for col, rate in sorted(offenders.items()))
        raise DataQualityError(f"null rate exceeds {threshold:.0%}: {detail}")
    return CheckResult("null_rates", True, f"all columns under {threshold:.0%} null")


def check_freshness(hours_since_update: float, *, max_age_hours: float = 24) -> CheckResult:
    """Assert data was updated within ``max_age_hours``."""
    if hours_since_update >= max_age_hours:
        raise DataQualityError(f"data is {hours_since_update:g}h old (max {max_age_hours:g}h)")
    return CheckResult("freshness", True, f"updated {hours_since_update:g}h ago")
