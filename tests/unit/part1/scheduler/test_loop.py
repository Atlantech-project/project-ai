"""The Part 1 scheduler (AI-040): when a pull is due, and the tick loop."""

from datetime import UTC, datetime, timedelta

import pytest

from part1.scheduler.loop import pull_due, run_loop
from tests.unit.part1.ingestion.stubs import capture, events

NOW = datetime(2026, 12, 7, 13, 10, tzinfo=UTC)


def test_the_first_pull_is_due_at_once() -> None:
    assert pull_due(None, NOW, interval_hours=6)


@pytest.mark.parametrize(
    ("age", "interval", "due"),
    [
        (timedelta(hours=5, minutes=59), 6, False),
        (timedelta(hours=6), 6, True),
        (timedelta(hours=1), 1, True),
        (timedelta(minutes=59), 1, False),
    ],
)
def test_the_interval_is_the_configured_hours(age: timedelta, interval: int, due: bool) -> None:
    assert pull_due(NOW - age, NOW, interval_hours=interval) is due


@pytest.mark.parametrize("interval", [0, -6])
def test_an_interval_below_one_hour_is_refused(interval: int) -> None:
    from common.config import ConfigurationError

    with pytest.raises(ConfigurationError, match="weather_pull_hours"):
        pull_due(None, NOW, interval_hours=interval)


def test_the_loop_ticks_until_stopped_and_survives_a_failed_tick(
    caplog: pytest.LogCaptureFixture,
) -> None:
    capture(caplog)
    ticks: list[datetime] = []
    sleeps: list[float] = []

    def tick(now: datetime) -> None:
        ticks.append(now)
        if len(ticks) == 1:
            raise RuntimeError("database gone")

    def sleep(seconds: float) -> None:
        sleeps.append(seconds)

    run_loop(
        tick,
        clock=lambda: NOW,
        sleep=sleep,
        stop=lambda: len(ticks) >= 3,
        tick_seconds=60,
    )
    assert len(ticks) == 3
    assert sleeps == [60, 60]
    failed = [e for e in events(caplog) if e["event"] == "part1_scheduler_tick_failed"]
    assert len(failed) == 1 and failed[0]["exception"] == "RuntimeError"
    assert "database gone" not in str(failed[0])


def test_the_factory_builds_the_primary_and_the_secondary_with_its_key_from_the_env() -> None:
    from decimal import Decimal

    from part1.ingestion.providers import OpenMeteoProvider, StormglassProvider
    from part1.providers.result import Location
    from part1.scheduler.loop import provider_factory

    position = Location(Decimal("31.46"), Decimal("31.76"))
    first, second = provider_factory({"AI_PROVIDER_SECONDARY_KEY": "k-1"})(
        position, Decimal("0.243")
    )
    assert isinstance(first, OpenMeteoProvider) and first.position == position
    assert first.msl_above_lat_m == Decimal("0.243")
    assert isinstance(second, StormglassProvider) and second.api_key == "k-1"
    assert provider_factory({})(position, None)[1].api_key is None  # type: ignore[attr-defined]


def test_a_failed_pull_does_not_skip_the_tide_job(
    caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    import part1.scheduler.loop as loop

    capture(caplog)
    calls: list[str] = []
    closed: list[bool] = []

    class FakeConnection:
        def close(self) -> None:
            closed.append(True)

    def pull(*args: object) -> None:
        calls.append("pull")
        raise ConnectionError("db")

    def tide(*args: object) -> None:
        calls.append("tide")

    monkeypatch.setattr(loop, "pull_tick", pull)
    monkeypatch.setattr(loop, "tide_tick", tide)
    loop.scheduler_tick(FakeConnection, lambda *a: [], NOW)  # type: ignore[arg-type]
    assert calls == ["pull", "tide"] and closed == [True]
    assert [
        e["exception"] for e in events(caplog) if e["event"] == "part1_scheduler_tick_failed"
    ] == ["ConnectionError"]
