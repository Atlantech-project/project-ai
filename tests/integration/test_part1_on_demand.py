"""A1 on-demand pull for one Part 1 run, against MySQL as `w_part1` (AI-041).

Providers answer with the AI-020 recordings of 2026-12-07, or fail; no network.
"""

from collections.abc import Iterator, Sequence
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

import pymysql
import pytest

from common.config import WorkerPart, load_env_settings, read_port_settings
from common.db.connection import WorkerConnection, connect_worker, dispose_engines
from part1.ingestion.on_demand import ENV_DATA_UNAVAILABLE, DataSource, on_demand_pull
from part1.ingestion.providers import OpenMeteoProvider, Provider, StormglassProvider
from part1.providers.result import Location
from tests.support.part1_env import (
    clear,
    recorded_open_meteo,
    recorded_stormglass,
    seed_active_set,
    seed_forecast_run,
    seed_port,
    seed_request,
    seed_setting,
    unreachable,
)
from tests.support.port_db import PortDatabase

pytestmark = pytest.mark.integration

NOW = datetime(2026, 12, 7, 13, 10, tzinfo=UTC)
# A run that covers the 72 h request horizon from NOW (2026-12-07 13:10 to 2026-12-10 13:10).
COVERING: dict[str, Any] = {
    "horizon_start": "2026-12-07 00:00:00",
    "horizon_end": "2026-12-12 23:00:00",
}


@pytest.fixture(autouse=True)
def fresh_sessions() -> Iterator[None]:
    yield
    dispose_engines()


@pytest.fixture
def root(port_db: PortDatabase) -> Iterator[pymysql.connections.Connection[Any]]:
    conn = port_db.root()
    clear(conn)
    seed_port(conn)
    seed_active_set(conn)
    seed_setting(conn, "part1_assessment_horizon_hours", "72")
    seed_setting(conn, "part1_stored_data_max_age_hours", "48")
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


def factory(*, up: bool) -> Any:
    def build(position: Location, z0: Decimal | None) -> Sequence[Provider]:
        return [
            OpenMeteoProvider(position, z0, get=recorded_open_meteo() if up else unreachable),
            StormglassProvider(position, "k", z0, get=recorded_stormglass() if up else unreachable),
        ]

    return build


def pull(worker: WorkerConnection, request_id: int, *, up: bool) -> Any:
    data = on_demand_pull(worker, request_id, read_port_settings(worker), factory(up=up), NOW)
    worker.commit()  # the runtime commits the run's writes; here the test does
    return data


def row(root: pymysql.connections.Connection[Any], run_id: int) -> dict[str, Any]:
    root.commit()
    with root.cursor(pymysql.cursors.DictCursor) as cursor:
        cursor.execute(
            "SELECT r.*, (SELECT COUNT(*) FROM environment_forecast_points p "
            "WHERE p.forecast_run_id = r.id) AS points FROM forecast_runs r WHERE r.id = %s",
            (run_id,),
        )
        found = cursor.fetchone()
    assert found is not None
    return dict(found)


def test_a_fresh_pull_writes_an_on_demand_run_carrying_the_request_id(
    root: Any, worker: WorkerConnection
) -> None:
    request = seed_request(root)
    seed_forecast_run(root, pulled_at="2026-12-07 12:00:00", **COVERING)  # never replaces a pull
    data = pull(worker, request, up=True)
    assert data.source is DataSource.FRESH and data.outcome is None
    assert data.forecast_run_id == data.pull_run_id
    stored = row(root, data.pull_run_id)
    assert (stored["pull_type"], stored["berthing_request_id"], stored["status"]) == (
        "ON_DEMAND",
        request,
        "SUCCESS",
    )
    assert stored["provider_rank"] == "PRIMARY" and stored["data_stale"] == 0
    assert stored["points"] == 168


def test_each_request_gets_its_own_pull_never_another_requests_result(
    root: Any, worker: WorkerConnection
) -> None:
    first, second = seed_request(root), seed_request(root)
    a = pull(worker, first, up=True)
    b = pull(worker, second, up=True)
    assert a.forecast_run_id != b.forecast_run_id
    assert row(root, a.pull_run_id)["berthing_request_id"] == first
    assert row(root, b.pull_run_id)["berthing_request_id"] == second


def test_both_failing_uses_recent_covering_scheduled_data_with_a_stale_warning(
    root: Any, worker: WorkerConnection
) -> None:
    request = seed_request(root)
    stored_run = seed_forecast_run(root, pulled_at="2026-12-07 03:10:00", **COVERING)  # 10 h
    data = pull(worker, request, up=False)
    assert data.source is DataSource.STORED and data.stale_warning is True
    assert data.forecast_run_id == stored_run and data.outcome is None
    failed = row(root, data.pull_run_id)
    assert (failed["pull_type"], failed["berthing_request_id"], failed["status"]) == (
        "ON_DEMAND",
        request,
        "FAILED",
    )
    assert failed["data_stale"] == 0 and failed["points"] == 0


def test_stored_data_older_than_48_hours_is_refused(root: Any, worker: WorkerConnection) -> None:
    request = seed_request(root)
    seed_forecast_run(
        root,
        pulled_at="2026-12-05 13:09:59",  # 48 h and 1 s before NOW
        horizon_start="2026-12-05 00:00:00",
        horizon_end="2026-12-14 00:00:00",
    )
    data = pull(worker, request, up=False)
    assert data.source is DataSource.UNAVAILABLE and data.outcome == ENV_DATA_UNAVAILABLE
    assert data.forecast_run_id is None
    assert row(root, data.pull_run_id)["data_stale"] == 1


def test_stored_data_exactly_48_hours_old_is_still_usable(
    root: Any, worker: WorkerConnection
) -> None:
    request = seed_request(root)
    run = seed_forecast_run(
        root,
        pulled_at="2026-12-05 13:10:00",
        horizon_start="2026-12-05 00:00:00",
        horizon_end="2026-12-14 00:00:00",
    )
    assert pull(worker, request, up=False).forecast_run_id == run


@pytest.mark.parametrize(
    ("start", "end"),
    [
        ("2026-12-07 00:00:00", "2026-12-10 13:00:00"),  # ends 10 min short of NOW + 72 h
        ("2026-12-07 14:00:00", "2026-12-12 23:00:00"),  # starts after NOW
    ],
)
def test_stored_data_not_covering_the_horizon_is_refused(
    root: Any, worker: WorkerConnection, start: str, end: str
) -> None:
    request = seed_request(root)
    seed_forecast_run(root, pulled_at="2026-12-07 03:10:00", horizon_start=start, horizon_end=end)
    data = pull(worker, request, up=False)
    assert data.outcome == ENV_DATA_UNAVAILABLE


def test_another_requests_on_demand_data_is_never_used(root: Any, worker: WorkerConnection) -> None:
    mine, other = seed_request(root), seed_request(root)
    seed_forecast_run(
        root,
        pulled_at="2026-12-07 12:00:00",
        pull_type="ON_DEMAND",
        berthing_request_id=other,
        **COVERING,
    )
    assert pull(worker, mine, up=False).outcome == ENV_DATA_UNAVAILABLE


def test_the_requests_own_earlier_on_demand_data_may_be_used(
    root: Any, worker: WorkerConnection
) -> None:
    mine = seed_request(root)
    own = seed_forecast_run(
        root,
        pulled_at="2026-12-07 12:00:00",
        pull_type="ON_DEMAND",
        berthing_request_id=mine,
        **COVERING,
    )
    assert pull(worker, mine, up=False).forecast_run_id == own


def test_failed_runs_are_never_used(root: Any, worker: WorkerConnection) -> None:
    request = seed_request(root)
    seed_forecast_run(root, pulled_at="2026-12-07 12:00:00", status="FAILED", **COVERING)
    data = pull(worker, request, up=False)
    assert data.outcome == ENV_DATA_UNAVAILABLE


def test_the_newest_usable_run_is_chosen(root: Any, worker: WorkerConnection) -> None:
    request = seed_request(root)
    seed_forecast_run(root, pulled_at="2026-12-07 01:10:00", **COVERING)
    newer = seed_forecast_run(root, pulled_at="2026-12-07 07:10:00", **COVERING)
    assert pull(worker, request, up=False).forecast_run_id == newer


def test_nothing_stored_at_all_is_env_data_unavailable(root: Any, worker: WorkerConnection) -> None:
    request = seed_request(root)
    data = pull(worker, request, up=False)
    assert data.outcome == ENV_DATA_UNAVAILABLE
    failed = row(root, data.pull_run_id)
    assert failed["status"] == "FAILED" and failed["berthing_request_id"] == request
    assert failed["data_stale"] == 1


def test_a_request_id_is_required(root: Any, worker: WorkerConnection) -> None:
    with pytest.raises(ValueError, match="berthing_request_id"):
        on_demand_pull(worker, 0, read_port_settings(worker), factory(up=True), NOW)
