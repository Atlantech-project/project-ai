"""Stub providers and log helpers for the A1 ingestion tests (no network)."""

import logging
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any, Final

import pytest

from common.units import Unit
from part1.ingestion.providers import Window
from part1.providers.result import ForecastPoint, ForecastResult, ProviderRank, assemble
from part1.providers.values import RunUnits

NOW: Final = datetime(2026, 12, 7, 13, 10, tzinfo=UTC)
UNITS: Final = RunUnits(Unit.KM_PER_HOUR, Unit.KM_PER_HOUR, Unit.METRES)


def hourly_result(
    source: str,
    rank: ProviderRank,
    start: datetime,
    hours: int,
    **values: Decimal | None,
) -> ForecastResult:
    """A SYNTHETIC result: one point per hour from `start`, every step with `values`."""
    first = start.replace(minute=0, second=0, microsecond=0)
    points = [
        ForecastPoint(valid_at=first + timedelta(hours=i), **values) for i in range(hours + 1)
    ]
    return assemble(
        source=source,
        provider_rank=rank,
        wind_speed_unit=UNITS.wind_speed_unit,
        current_speed_unit=UNITS.current_speed_unit,
        visibility_unit=UNITS.visibility_unit,
        points=points,
        not_supplied=(),
        datum_offset_known=True,
    )


@dataclass
class StubProvider:
    """Answers with `answer(window)`, or raises `error`. Records each window asked for."""

    source: str
    rank: ProviderRank
    answer: Callable[[Window], ForecastResult] | None = None
    error: Exception | None = None
    default_units: RunUnits = UNITS
    calls: list[Window] = field(default_factory=list)

    def fetch(self, window: Window) -> ForecastResult:
        self.calls.append(window)
        if self.error is not None:
            raise self.error
        assert self.answer is not None
        return self.answer(window)


def covering(source: str, rank: ProviderRank, **values: Decimal | None) -> StubProvider:
    """A provider whose answer covers whatever window it is asked for."""

    def answer(window: Window) -> ForecastResult:
        hours = int((window.end - window.start).total_seconds() // 3600) + 2
        return hourly_result(source, rank, window.start, hours, **values)

    return StubProvider(source, rank, answer=answer)


def primary(**values: Decimal | None) -> StubProvider:
    return covering("OPEN_METEO", ProviderRank.PRIMARY, **values)


def secondary(**values: Decimal | None) -> StubProvider:
    return covering("STORMGLASS", ProviderRank.SECONDARY, **values)


def failing(source: str, rank: ProviderRank, error: Exception) -> StubProvider:
    return StubProvider(source, rank, error=error)


def events(caplog: pytest.LogCaptureFixture) -> list[Mapping[str, Any]]:
    """Every `log_event` line as its fields, with `event` and `level` added."""
    return [
        {**getattr(r, "fields", {}), "event": r.getMessage(), "level": r.levelno}
        for r in caplog.records
        if hasattr(r, "fields")
    ]


def capture(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.INFO, logger="common.runtime")
