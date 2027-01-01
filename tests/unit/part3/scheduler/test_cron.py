"""The 5-field cron of `part3_evaluation_cron` (AI-073, CT-18 §4: UTC)."""

from datetime import UTC, datetime, timedelta, timezone

import pytest

from common.config import ConfigurationError
from part3.scheduler.cron import parse_cron

MONDAY = datetime(2026, 11, 2, tzinfo=UTC)


@pytest.mark.parametrize(
    ("text", "moment", "expected"),
    [
        ("* * * * *", MONDAY, True),
        ("0 2 * * *", MONDAY.replace(hour=2), True),
        ("0 2 * * *", MONDAY.replace(hour=2, minute=1), False),
        ("0 2 * * *", MONDAY.replace(hour=3), False),
        ("  0   2 * * * ", MONDAY.replace(hour=2), True),
        ("0,30 1-3 * * *", MONDAY.replace(hour=3, minute=30), True),
        ("0,30 1-3 * * *", MONDAY.replace(hour=4), False),
        ("*/15 * * * *", MONDAY.replace(minute=45), True),
        ("*/15 * * * *", MONDAY.replace(minute=50), False),
        ("0 8-18/5 * * *", MONDAY.replace(hour=13), True),
        ("0 8-18/5 * * *", MONDAY.replace(hour=14), False),
        ("0 0 * 11 *", MONDAY, True),
        ("0 0 * 12 *", MONDAY, False),
        ("0 0 * * 1", MONDAY, True),
        ("0 0 * * 0", MONDAY, False),
        ("0 0 * * 0", MONDAY - timedelta(days=1), True),
        ("0 0 * * 7", MONDAY - timedelta(days=1), True),
        ("0 0 * * 5-7", MONDAY - timedelta(days=1), True),
        # Both day fields restricted: either may match. Otherwise both must.
        ("0 0 15 * 1", MONDAY, True),
        ("0 0 2 * 5", MONDAY, True),
        ("0 0 15 * 5", MONDAY, False),
        ("0 0 15 * *", MONDAY, False),
    ],
)
def test_a_minute_matches(text: str, moment: datetime, expected: bool) -> None:
    assert parse_cron("k", text).matches(moment) is expected


@pytest.mark.parametrize(
    "text",
    [
        "",
        "0 2 * *",
        "0 2 * * * *",
        "60 2 * * *",
        "0 24 * * *",
        "0 2 0 * *",
        "0 2 32 * *",
        "0 2 * 13 *",
        "0 2 * * 8",
        "*/0 2 * * *",
        "0 5-2 * * *",
        "5/10 2 * * *",
        "0 2 * * MON",
        "@daily",
        "-1 2 * * *",
        "0, 2 * * *",
        "0 ٢ * * *",
    ],
)
def test_an_invalid_cron_is_a_configuration_error_naming_the_key(text: str) -> None:
    with pytest.raises(ConfigurationError, match="part3_evaluation_cron") as caught:
        parse_cron("part3_evaluation_cron", text)
    assert caught.value.keys == ("part3_evaluation_cron",)
    assert not text or text not in str(caught.value)


def test_due_covers_the_interval_after_the_last_check_up_to_now() -> None:
    cron = parse_cron("k", "0 2 * * *")
    two = MONDAY.replace(hour=2)
    second = timedelta(seconds=1)
    assert cron.due(two - second, two)
    assert cron.due(two - timedelta(minutes=5), two + timedelta(minutes=5))
    assert not cron.due(two, two + timedelta(minutes=1))
    assert not cron.due(two - timedelta(minutes=2), two - second)
    assert not cron.due(two + second, two - second)


def test_the_cron_is_read_in_utc() -> None:
    cairo = timezone(timedelta(hours=2))
    moment = datetime(2026, 11, 2, 4, tzinfo=cairo)
    cron = parse_cron("k", "0 2 * * *")
    assert cron.matches(moment)
    assert cron.due(moment - timedelta(minutes=1), moment)
