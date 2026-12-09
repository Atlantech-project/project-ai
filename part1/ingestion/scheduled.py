"""One scheduled A1 pull (AI-040): PRIMARY, then SECONDARY; one `forecast_runs` row per pull.

Settings are read per job (CT-18 §4): the pull covers at least `part1_assessment_horizon_hours`
from now, and asks for that plus `part1_stored_data_max_age_hours`, so a stored run still covers a
request's horizon for as long as it may be used (AI-041). Nothing earlier is changed or deleted.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Final

from common.config import PortSettings, WorkerPart
from common.db.repository import WorkerRepository
from common.runtime.runs import Connection
from part1.ingestion.providers import Provider, Window
from part1.ingestion.pull import ProviderFailure, pull_with_fallback
from part1.ingestion.store import (
    SCHEDULED,
    is_stale,
    latest_scheduled_success,
    read_port_position,
    write_failed,
    write_success,
)
from part1.providers.result import Location
from part1.tide.datum_offset import active_datum_offset

HORIZON_KEY: Final = "part1_assessment_horizon_hours"
MAX_AGE_KEY: Final = "part1_stored_data_max_age_hours"

# Builds the providers for the port position and Z0 (None: sea level stays NULL).
ProviderFactory = Callable[[Location, Decimal | None], Sequence[Provider]]


@dataclass(frozen=True)
class PullReport:
    run_id: int
    status: str  # SUCCESS or FAILED
    provider_rank: str | None
    data_stale: bool
    failures: tuple[ProviderFailure, ...]


def scheduled_pull(
    connection: Connection,
    settings: PortSettings,
    build_providers: ProviderFactory,
    now: datetime,
) -> PullReport:
    """Pull, then write one run. The caller commits."""
    horizon = settings.get_int(HORIZON_KEY)
    max_age = settings.get_int(MAX_AGE_KEY)
    offset = active_datum_offset(connection)
    providers = build_providers(
        read_port_position(connection), None if offset is None else offset.msl_above_datum_m
    )
    required = Window(now, now + timedelta(hours=horizon))
    extent = Window(now, now + timedelta(hours=horizon + max_age))
    outcome = pull_with_fallback(providers, extent, required, pull_type=SCHEDULED)
    repository = WorkerRepository(connection, WorkerPart.PART1)
    if outcome.result is not None:
        run_id = write_success(repository, outcome.result, pull_type=SCHEDULED, pulled_at=now)
        rank = outcome.result.provider_rank.value
        return PullReport(run_id, "SUCCESS", rank, False, outcome.failures)
    latest = latest_scheduled_success(connection)
    stale = is_stale(None if latest is None else latest.pulled_at, now, max_age_hours=max_age)
    ordered = sorted(providers, key=lambda p: p.rank.value)  # PRIMARY sorts first
    run_id = write_failed(
        repository,
        sources=[p.source for p in ordered],
        units=ordered[0].default_units,
        pull_type=SCHEDULED,
        pulled_at=now,
        data_stale=stale,
    )
    return PullReport(run_id, "FAILED", None, stale, outcome.failures)
