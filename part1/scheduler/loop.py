"""The Part 1 scheduler loop (AI-040, AI-042; D16: inside Part 1, no Laravel call).

Each tick opens a session as `w_part1` and runs two jobs, each in its own transaction and each
reading `port_settings` (per job, no cache, CT-18 §4):
- the A1 pull, when the latest SCHEDULED pull, successful or failed, is `weather_pull_hours` or
  more old. A failed pull waits for the next interval: DEC-04 retries cover queue jobs only;
- the A2 tide run, daily (`tide_horizon_days` ahead). A failed computation writes nothing, is
  logged, and leaves the previous run current; it is tried again on the next tick.
A job that fails is logged and the loop goes on.
"""

import logging
import os
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Final

from common.config import (
    ConfigurationError,
    OptionalEnvVar,
    WorkerPart,
    load_env_settings,
    read_port_settings,
)
from common.db.connection import connect_worker, transaction
from common.runtime.logs import configure_logging, log_event
from common.runtime.runs import Connection
from part1.ingestion.providers import OpenMeteoProvider, Provider, StormglassProvider
from part1.ingestion.scheduled import ProviderFactory, PullReport, scheduled_pull
from part1.ingestion.store import latest_scheduled_attempt
from part1.providers.result import Location
from part1.tide.compute import Heights, daily_tide_run, heights_on_datum

INTERVAL_KEY: Final = "weather_pull_hours"
TICK_SECONDS: Final = 60
TICK_FAILED: Final = "part1_scheduler_tick_failed"
TIDE_FAILED: Final = "tide_computation_failed"


def pull_due(last_attempt: datetime | None, now: datetime, *, interval_hours: int) -> bool:
    if interval_hours < 1:
        raise ConfigurationError(f"{INTERVAL_KEY} must be at least 1, not {interval_hours}")
    return last_attempt is None or now - last_attempt >= timedelta(hours=interval_hours)


def pull_tick(
    connection: Connection, build_providers: ProviderFactory, now: datetime
) -> PullReport | None:
    """Pull if due, in one transaction. Returns the report, or None when not due."""
    with transaction(connection):
        settings = read_port_settings(connection)
        interval = settings.get_int(INTERVAL_KEY)
        if not pull_due(latest_scheduled_attempt(connection), now, interval_hours=interval):
            return None
        report = scheduled_pull(connection, settings, build_providers, now)
    log_event(
        logging.INFO,
        "forecast_pull_done",
        {
            "pull_type": "SCHEDULED",
            "forecast_run_id": report.run_id,
            "status": report.status,
            "provider_rank": report.provider_rank,
            "data_stale": report.data_stale,
        },
    )
    return report


def tide_tick(
    connection: Connection, now: datetime, heights: Heights = heights_on_datum
) -> int | None:
    """Compute the daily tide run if due. On any error: nothing written, logged, None."""
    try:
        with transaction(connection):
            run_id = daily_tide_run(connection, read_port_settings(connection), now, heights)
    except Exception as error:  # noqa: BLE001 - keep the existing predictions (architecture §7.3)
        log_event(logging.ERROR, TIDE_FAILED, {"exception": type(error).__name__})
        return None
    if run_id is not None:
        log_event(logging.INFO, "tide_computation_done", {"tide_prediction_run_id": run_id})
    return run_id


def scheduler_tick(
    connect: Callable[[], Connection], build_providers: ProviderFactory, now: datetime
) -> None:
    """One tick: the pull, then the tide job, so a failed pull never skips the tide."""
    connection = connect()
    try:
        try:
            pull_tick(connection, build_providers, now)
        except Exception as error:  # noqa: BLE001 - logged; the tide job still runs
            log_event(logging.ERROR, TICK_FAILED, {"exception": type(error).__name__})
        tide_tick(connection, now)
    finally:
        connection.close()


def run_loop(
    tick: Callable[[datetime], object],
    *,
    clock: Callable[[], datetime],
    sleep: Callable[[float], None],
    stop: Callable[[], bool],
    tick_seconds: float = TICK_SECONDS,
) -> None:
    """Call `tick` until `stop()`; a failing tick is logged (type only) and skipped."""
    while True:
        try:
            tick(clock())
        except Exception as error:  # noqa: BLE001 - the scheduler must outlive one bad tick
            log_event(logging.ERROR, TICK_FAILED, {"exception": type(error).__name__})
        if stop():
            return
        sleep(tick_seconds)


def provider_factory(env: Mapping[str, str]) -> ProviderFactory:
    """Open-Meteo (no key on the free API) and Stormglass with `AI_PROVIDER_SECONDARY_KEY`."""
    key = env.get(OptionalEnvVar.PROVIDER_SECONDARY.value)

    def build(position: Location, z0: Decimal | None) -> Sequence[Provider]:
        return [OpenMeteoProvider(position, z0), StormglassProvider(position, key, z0)]

    return build


def main(env: Mapping[str, str] = os.environ) -> int:  # pragma: no cover - process entry point
    configure_logging()
    settings = load_env_settings(env, WorkerPart.PART1)
    build = provider_factory(env)

    def tick(now: datetime) -> None:
        scheduler_tick(lambda: connect_worker(settings), build, now)

    run_loop(tick, clock=lambda: datetime.now(UTC), sleep=time.sleep, stop=lambda: False)
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
