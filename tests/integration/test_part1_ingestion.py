"""A1 scheduled ingestion against MySQL as `w_part1` (AI-040), with stubbed providers.

The providers answer with the payloads AI-020 recorded on 2026-12-07, or fail; no network.
"""

from collections.abc import Iterator, Sequence
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any

import pymysql
import pytest

from common.config import WorkerPart, load_env_settings, read_port_settings
from common.db.connection import WorkerConnection, connect_worker, dispose_engines
from part1.ingestion.providers import OpenMeteoProvider, Provider, StormglassProvider
from part1.ingestion.scheduled import scheduled_pull
from part1.providers.result import Location
from part1.scheduler.loop import pull_tick
from tests.support.part1_env import (
    clear,
    recorded_open_meteo,
    recorded_stormglass,
    seed_active_set,
    seed_port,
    seed_setting,
    unreachable,
)
from tests.support.port_db import PortDatabase

pytestmark = pytest.mark.integration

NOW = datetime(2026, 12, 7, 13, 10, tzinfo=UTC)
Z0 = Decimal("0.243")


@pytest.fixture(autouse=True)
def fresh_sessions() -> Iterator[None]:
    yield
    dispose_engines()


@pytest.fixture
def root(port_db: PortDatabase) -> Iterator[pymysql.connections.Connection[Any]]:
    conn = port_db.root()
    clear(conn)
    seed_port(conn)
    for key, value in (
        ("part1_assessment_horizon_hours", "72"),
        ("part1_stored_data_max_age_hours", "48"),
        ("weather_pull_hours", "6"),
    ):
        seed_setting(conn, key, value)
    try:
        yield conn
    finally:
        try:
            clear(conn)
        finally:
            conn.close()


@pytest.fixture
def worker(port_db: PortDatabase, root: Any) -> Iterator[WorkerConnection]:
    settings = load_env_settings(port_db.worker_env(WorkerPart.PART1), WorkerPart.PART1)
    connection = connect_worker(settings)
    try:
        yield connection
    finally:
        connection.rollback()
        connection.close()


def factory(*, primary_up: bool = True, secondary_up: bool = True) -> Any:
    def build(position: Location, z0: Decimal | None) -> Sequence[Provider]:
        return [
            OpenMeteoProvider(
                position, z0, get=recorded_open_meteo() if primary_up else unreachable
            ),
            StormglassProvider(
                position, "test-key", z0, get=recorded_stormglass() if secondary_up else unreachable
            ),
        ]

    return build


def runs(root: pymysql.connections.Connection[Any]) -> list[dict[str, Any]]:
    root.commit()
    with root.cursor(pymysql.cursors.DictCursor) as cursor:
        cursor.execute(
            "SELECT r.*, (SELECT COUNT(*) FROM environment_forecast_points p "
            "WHERE p.forecast_run_id = r.id) AS points FROM forecast_runs r ORDER BY r.id"
        )
        return list(cursor.fetchall())


def first_sea_level(root: pymysql.connections.Connection[Any], run_id: int) -> Decimal | None:
    with root.cursor() as cursor:
        cursor.execute(
            "SELECT sea_level FROM environment_forecast_points WHERE forecast_run_id = %s "
            "ORDER BY valid_at LIMIT 1",
            (run_id,),
        )
        row = cursor.fetchone()
    assert row is not None
    return row[0]  # type: ignore[no-any-return]


def test_primary_success_writes_one_scheduled_primary_run_with_its_points(
    root: Any, worker: WorkerConnection
) -> None:
    seed_active_set(root)
    report = pull_tick(worker, factory(), NOW)
    assert report is not None and report.status == "SUCCESS"
    (run,) = runs(root)
    assert run["id"] == report.run_id
    assert (run["pull_type"], run["provider_rank"], run["status"]) == (
        "SCHEDULED",
        "PRIMARY",
        "SUCCESS",
    )
    assert run["source"] == "OPEN_METEO" and run["data_stale"] == 0
    assert run["berthing_request_id"] is None
    assert run["pulled_at"] == NOW.replace(tzinfo=None, second=0)
    assert run["horizon_start"] <= NOW.replace(tzinfo=None)
    assert run["horizon_end"] >= (NOW + timedelta(hours=72)).replace(tzinfo=None)
    assert run["wind_speed_unit"] == "KM_PER_HOUR"
    assert run["points"] == 168
    # Sea level converted MSL -> LAT with Z0 of the active set (0.243 m).
    assert first_sea_level(root, run["id"]) is not None


def test_sea_level_is_the_provider_value_plus_z0(root: Any, worker: WorkerConnection) -> None:
    seed_active_set(root)
    pull_tick(worker, factory(), NOW)
    (run,) = runs(root)
    from part1.providers.open_meteo import parse
    from part1.providers.result import load_payload
    from tests.support.part1_env import FIXTURES

    forecast = load_payload((FIXTURES / "openmeteo_forecast_damietta_2026-12-07.json").read_bytes())
    marine = load_payload((FIXTURES / "openmeteo_marine_damietta_2026-12-07.json").read_bytes())
    msl = parse(forecast, marine, msl_above_lat_m=Decimal(0)).points[0].sea_level
    assert msl is not None
    assert first_sea_level(root, run["id"]) == msl + Z0


def test_without_an_active_tide_set_sea_level_stays_null(
    root: Any, worker: WorkerConnection
) -> None:
    pull_tick(worker, factory(), NOW)
    (run,) = runs(root)
    assert first_sea_level(root, run["id"]) is None


def test_a_failed_primary_writes_a_secondary_run(root: Any, worker: WorkerConnection) -> None:
    seed_active_set(root)
    report = pull_tick(worker, factory(primary_up=False), NOW)
    assert report is not None
    assert [f.code for f in report.failures] == ["NETWORK_ERROR"]
    (run,) = runs(root)
    assert (run["source"], run["provider_rank"], run["status"]) == (
        "STORMGLASS",
        "SECONDARY",
        "SUCCESS",
    )
    assert run["data_stale"] == 0 and run["points"] > 72
    assert run["wind_speed_unit"] == "METRES_PER_SECOND"


def test_both_failing_writes_a_failed_run_and_keeps_every_earlier_run(
    root: Any, worker: WorkerConnection
) -> None:
    earlier = pull_tick(worker, factory(), NOW - timedelta(hours=10))
    assert earlier is not None
    before = runs(root)
    report = pull_tick(worker, factory(primary_up=False, secondary_up=False), NOW)
    assert report is not None and report.status == "FAILED"
    after = runs(root)
    assert after[: len(before)] == before  # nothing changed or deleted
    failed = after[-1]
    assert failed["status"] == "FAILED" and failed["points"] == 0
    assert failed["source"] == "OPEN_METEO,STORMGLASS"
    assert failed["provider_rank"] is None
    assert failed["horizon_start"] is None and failed["horizon_end"] is None
    assert failed["pull_type"] == "SCHEDULED" and failed["berthing_request_id"] is None
    assert failed["wind_speed_unit"] == "KM_PER_HOUR"  # the PRIMARY's documented default
    # The latest successful data is 10 h old, within the 48 h limit: not stale.
    assert failed["data_stale"] == 0 and report.data_stale is False


def test_both_failing_after_the_allowed_age_marks_the_run_stale(
    root: Any, worker: WorkerConnection
) -> None:
    pull_tick(worker, factory(), NOW - timedelta(hours=49))
    report = pull_tick(worker, factory(primary_up=False, secondary_up=False), NOW)
    assert report is not None and report.data_stale is True
    assert runs(root)[-1]["data_stale"] == 1


def test_both_failing_with_no_data_at_all_is_stale(root: Any, worker: WorkerConnection) -> None:
    report = pull_tick(worker, factory(primary_up=False, secondary_up=False), NOW)
    assert report is not None and report.data_stale is True
    (run,) = runs(root)
    assert run["status"] == "FAILED" and run["data_stale"] == 1


def test_the_pull_interval_comes_from_weather_pull_hours(
    root: Any, worker: WorkerConnection
) -> None:
    assert pull_tick(worker, factory(), NOW) is not None
    assert pull_tick(worker, factory(), NOW + timedelta(hours=1)) is None  # 6 h not yet passed
    seed_setting(root, "weather_pull_hours", "1")  # read again on the next tick
    assert pull_tick(worker, factory(), NOW + timedelta(hours=1)) is not None
    assert len(runs(root)) == 2


def test_a_failed_pull_also_waits_for_the_next_interval(
    root: Any, worker: WorkerConnection
) -> None:
    pull_tick(worker, factory(primary_up=False, secondary_up=False), NOW)
    assert pull_tick(worker, factory(), NOW + timedelta(hours=5)) is None
    assert pull_tick(worker, factory(), NOW + timedelta(hours=6)) is not None


def test_a_missing_setting_fails_the_pull_and_writes_nothing(
    root: Any, worker: WorkerConnection
) -> None:
    from common.config import ConfigurationError

    with root.cursor() as cursor:
        cursor.execute("DELETE FROM port_settings WHERE setting_key = 'weather_pull_hours'")
    root.commit()
    with pytest.raises(ConfigurationError, match="weather_pull_hours"):
        pull_tick(worker, factory(), NOW)
    assert runs(root) == []


def test_scheduled_pull_reads_the_horizon_per_job(root: Any, worker: WorkerConnection) -> None:
    asked: list[str] = []

    def build(position: Location, z0: Decimal | None) -> Sequence[Provider]:
        return [OpenMeteoProvider(position, z0, get=recorded_open_meteo(asked))]

    seed_setting(root, "part1_assessment_horizon_hours", "24")
    seed_setting(root, "part1_stored_data_max_age_hours", "24")
    scheduled_pull(worker, read_port_settings(worker), build, NOW)
    worker.rollback()
    # 48 h from 2026-12-07 13:10 ends 2026-12-09 13:10: three days from midnight.
    assert all("forecast_days=3" in url for url in asked)


def test_a_z0_file_on_another_datum_than_the_set_is_a_configuration_error(
    root: Any, worker: WorkerConnection
) -> None:
    from common.config import ConfigurationError

    seed_active_set(root, datum="CD")  # the EOT20 file says LAT
    with pytest.raises(ConfigurationError, match="datum_reference is CD"):
        pull_tick(worker, factory(), NOW)
    assert runs(root) == []


def test_no_port_profile_is_a_configuration_error(root: Any, worker: WorkerConnection) -> None:
    from common.config import ConfigurationError

    with root.cursor() as cursor:
        cursor.execute("DELETE FROM port_profiles")
    root.commit()
    with pytest.raises(ConfigurationError, match="port_profiles"):
        pull_tick(worker, factory(), NOW)
    assert runs(root) == []
