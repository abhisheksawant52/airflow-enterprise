"""Unit tests for the pure data-quality helpers (no Airflow required)."""

from __future__ import annotations

import pytest

from airflow_enterprise.quality import (
    DataQualityError,
    check_freshness,
    check_null_rates,
    check_row_count,
)


def test_check_row_count_passes_within_range() -> None:
    result = check_row_count(500)
    assert result.passed
    assert result.name == "row_count"


@pytest.mark.parametrize("bad_count", [0, 2_000_000])
def test_check_row_count_out_of_range(bad_count: int) -> None:
    with pytest.raises(DataQualityError):
        check_row_count(bad_count)


def test_check_null_rates_passes_under_threshold() -> None:
    result = check_null_rates({"id": 0.0, "value": 0.02})
    assert result.passed


def test_check_null_rates_flags_offenders() -> None:
    with pytest.raises(DataQualityError, match="value"):
        check_null_rates({"id": 0.0, "value": 0.2})


def test_check_freshness_passes_when_recent() -> None:
    assert check_freshness(2).passed


def test_check_freshness_fails_when_stale() -> None:
    with pytest.raises(DataQualityError):
        check_freshness(48)
