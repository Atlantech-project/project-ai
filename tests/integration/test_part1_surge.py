"""A3 surge from stored runs, against MySQL as `w_part1` (AI-043). Values are SYNTHETIC."""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any

import pymysql
import pytest

from common.config import ConfigurationError, WorkerPart, load_env_settings, read_port_settings
from common.db.connection import WorkerConnection, connect_worker, dispose_engines
from part1.surge.residual import GAP_KEY, surge_for_runs
from tests.support.part1_env import clear, seed_active_set, seed_forecast_run, seed_setting
from tests.support.port_db import PortDatabase, seed_row

pytestmark = pytest.mark.integration

T0 = datetime(2026, 12, 7, 0, tzinfo=UTC)
HOUR = timedelta(hours=1)


@pytest.fixture(autouse=True)
def fresh_sessions() -> Iterator[None]:
    yield
    dispose_engines()


@pytest.fixture
def root(port_db: PortDatabase) -> Iterator[pymysql.connections.Connection[Any]]:
    conn = port_db.root()
    clear(conn)
    seed_setting(conn, GAP_KEY, "60")  # the test's value; the default is Proposed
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


def sql(value: datetime) -> str:
    return value.strftime("%Y-%m-%d %H:%M:%S")


def forecast(root: Any, sea_levels: list[str | None]) -> int:
    run = seed_forecast_run(
        root,
        pulled_at=sql(T0),
        horizon_start=sql(T0),
        horizon_end=sql(T0 + (len(sea_levels) - 1) * HOUR),
    )
    for i, value in enumerate(sea_levels):
        seed_row(
            root,
            "environment_forecast_points",
            forecast_run_id=run,
            valid_at=sql(T0 + i * HOUR),
            sea_level=value,
        )
    return run


def tide(root: Any, set_id: int, heights: list[str]) -> int:
    run = seed_row(
        root,
        "tide_prediction_runs",
        constituent_set_id=set_id,
        computed_at=sql(T0),
        horizon_start=sql(T0),
        horizon_end=sql(T0 + (len(heights) - 1) * HOUR),
    )
    for i, value in enumerate(heights):
        seed_row(
            root,
            "tide_prediction_points",
            tide_prediction_run_id=run,
            valid_at=sql(T0 + i * HOUR),
            height=value,
        )
    return run


def test_surge_from_the_stored_forecast_and_tide_runs(root: Any, worker: WorkerConnection) -> None:
    set_id = seed_active_set(root)  # EOT20_DAMIETTA_V1, LAT; Z0 file on LAT
    f = forecast(root, ["0.900", "1.000", None, None, "0.800"])
    t = tide(root, set_id, ["0.700", "0.800", "0.900", "0.800", "0.700"])
    steps = [T0 + i * timedelta(minutes=30) for i in range(9)]
    surge = surge_for_runs(worker, f, t, steps, read_port_settings(worker))
    assert [p.surge_m for p in surge] == [
        Decimal("0.200"),
        Decimal("0.200"),  # 0.950 - 0.750
        Decimal("0.200"),
        None,  # gap of 3 h in the sea level: not bridged at 60 min
        None,
        None,
        None,
        None,
        Decimal("0.100"),
    ]


def test_a_tide_run_on_another_datum_is_a_configuration_error(
    root: Any, worker: WorkerConnection
) -> None:
    seed_active_set(root)  # sea level is put on LAT with this set's Z0
    other = seed_row(
        root,
        "tide_constituent_sets",
        version_label="OLD_MSL_SET",
        datum_reference="MSL",
        valid_from="2025-01-01",
        is_active=0,
    )
    f = forecast(root, ["0.900", "0.950"])
    t = tide(root, other, ["0.700", "0.750"])
    with pytest.raises(ConfigurationError, match="datum"):
        surge_for_runs(worker, f, t, [T0], read_port_settings(worker))


def test_without_z0_and_without_sea_level_the_surge_is_null(
    root: Any, worker: WorkerConnection
) -> None:
    set_id = seed_active_set(root, label="SET_WITHOUT_Z0_FILE")
    f = forecast(root, [None, None])
    t = tide(root, set_id, ["0.700", "0.800"])
    surge = surge_for_runs(worker, f, t, [T0, T0 + HOUR], read_port_settings(worker))
    assert [p.surge_m for p in surge] == [None, None]
