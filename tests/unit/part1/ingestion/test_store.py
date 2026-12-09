"""When stored forecast data counts as stale (AI-040): the `data_stale` column comment."""

from datetime import UTC, datetime, timedelta

import pytest

from part1.ingestion.store import is_stale

NOW = datetime(2026, 12, 7, 13, 10, tzinfo=UTC)


def test_no_successful_data_at_all_is_stale() -> None:
    assert is_stale(None, NOW, max_age_hours=48)


@pytest.mark.parametrize(
    ("age", "stale"),
    [
        (timedelta(hours=47, minutes=59), False),
        (timedelta(hours=48), False),  # "within 48 hours" includes the limit itself
        (timedelta(hours=48, seconds=1), True),
    ],
)
def test_older_than_the_allowed_age_is_stale(age: timedelta, stale: bool) -> None:
    assert is_stale(NOW - age, NOW, max_age_hours=48) is stale
