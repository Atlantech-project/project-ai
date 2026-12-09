"""A2 astronomical tide against MySQL as `w_part1` (AI-042): daily job, error path, missing hours.

The constituent set is the committed `EOT20_DAMIETTA_V1` (AI-021), onboarded the way the Backend
would; Z0 comes from its provenance file. The fixed-period check compares the stored points with
pyTMD's prediction from the unrounded EOT20 constants at the same cell (CI, criterion 3).
"""

import csv
import json
from collections.abc import Iterator, Sequence
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any, Final

import numpy as np
import pymysql
import pytest

from common.config import ConfigurationError, WorkerPart, load_env_settings
from common.db.connection import WorkerConnection, connect_worker, dispose_engines
from part1.scheduler.loop import tide_tick
from part1.tide.compute import Constituent, ensure_tide, read_constituents
from tests.support.part1_env import clear, seed_active_set, seed_setting
from tests.support.port_db import PortDatabase
from tools.tide.constituents import as_datetime64, predict_harmonics, rounding_bound

pytestmark = pytest.mark.integration

ROOT: Final = Path(__file__).resolve().parents[2]
SET_CSV: Final = ROOT / "data" / "tide" / "EOT20_DAMIETTA_V1.csv"
MODEL_CELL: Final = ROOT / "tests" / "fixtures" / "tide" / "EOT20_DAMIETTA_V1_model_cell.json"
NOW: Final = datetime(2026, 12, 7, 13, 10, tzinfo=UTC)
Z0: Final = 0.243


@pytest.fixture(autouse=True)
def fresh_sessions() -> Iterator[None]:
    yield
    dispose_engines()


def onboard(root: pymysql.connections.Connection[Any], label: str = "EOT20_DAMIETTA_V1") -> int:
    set_id = seed_active_set(root, label=label)
    with SET_CSV.open(encoding="utf-8", newline="") as handle, root.cursor() as cursor:
        for row in csv.DictReader(handle):
            cursor.execute(
                "INSERT INTO tide_constituents (constituent_set_id, constituent_code, amplitude, "
                "phase_lag, speed_deg_per_hour) VALUES (%s, %s, %s, %s, %s)",
                (
                    set_id,
                    row["constituent_code"],
                    row["amplitude"],
                    row["phase_lag"],
                    row["speed_deg_per_hour"],
                ),
            )
    root.commit()
    return set_id


@pytest.fixture
def root(port_db: PortDatabase) -> Iterator[pymysql.connections.Connection[Any]]:
    conn = port_db.root()
    clear(conn)
    seed_setting(conn, "tide_horizon_days", "5")  # the test's value; the default is Proposed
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


def tide_runs(root: pymysql.connections.Connection[Any]) -> list[dict[str, Any]]:
    root.commit()
    with root.cursor(pymysql.cursors.DictCursor) as cursor:
        cursor.execute(
            "SELECT r.*, (SELECT COUNT(*) FROM tide_prediction_points p "
            "WHERE p.tide_prediction_run_id = r.id) AS points FROM tide_prediction_runs r "
            "ORDER BY r.id"
        )
        return list(cursor.fetchall())


def points(root: pymysql.connections.Connection[Any], run_id: int) -> list[tuple[datetime, Any]]:
    root.commit()
    with root.cursor() as cursor:
        cursor.execute(
            "SELECT valid_at, height FROM tide_prediction_points "
            "WHERE tide_prediction_run_id = %s ORDER BY valid_at",
            (run_id,),
        )
        return list(cursor.fetchall())


def test_the_daily_job_writes_a_run_covering_the_configured_horizon(
    root: Any, worker: WorkerConnection
) -> None:
    set_id = onboard(root)
    run_id = tide_tick(worker, NOW)
    (run,) = tide_runs(root)
    assert run["id"] == run_id and run["constituent_set_id"] == set_id
    assert run["computed_at"] == datetime(2026, 12, 7, 13, 10)
    assert run["horizon_start"] == datetime(2026, 12, 7, 13)
    assert run["horizon_end"] == datetime(2026, 12, 12, 13)  # tide_horizon_days = 5
    assert run["points"] == 121  # hourly, both ends included
    assert run_id is not None
    stored = points(root, run_id)
    assert [t for t, _ in stored][:2] == [datetime(2026, 12, 7, 13), datetime(2026, 12, 7, 14)]


def test_the_horizon_is_read_per_job(root: Any, worker: WorkerConnection) -> None:
    onboard(root)
    seed_setting(root, "tide_horizon_days", "2")
    tide_tick(worker, NOW)
    assert tide_runs(root)[-1]["points"] == 49


def test_the_job_runs_once_a_day(root: Any, worker: WorkerConnection) -> None:
    onboard(root)
    assert tide_tick(worker, NOW) is not None
    assert tide_tick(worker, NOW + timedelta(hours=23)) is None
    assert tide_tick(worker, NOW + timedelta(hours=24)) is not None
    assert len(tide_runs(root)) == 2


def test_a_failed_computation_keeps_the_previous_run_current_and_writes_nothing(
    root: Any, worker: WorkerConnection, caplog: pytest.LogCaptureFixture
) -> None:
    import logging

    caplog.set_level(logging.INFO, logger="common.runtime")
    onboard(root)
    first = tide_tick(worker, NOW)

    def broken(c: Sequence[Constituent], z0: Decimal, times: Sequence[datetime]) -> list[Decimal]:
        raise FloatingPointError("pyTMD failed")

    assert tide_tick(worker, NOW + timedelta(hours=24), heights=broken) is None
    assert [r["id"] for r in tide_runs(root)] == [first]
    failed = [r for r in caplog.records if r.getMessage() == "tide_computation_failed"]
    assert len(failed) == 1 and failed[0].__dict__["fields"]["exception"] == "FloatingPointError"


def test_a_failure_while_writing_points_leaves_no_partial_run(
    root: Any, worker: WorkerConnection
) -> None:
    onboard(root)
    first = tide_tick(worker, NOW)

    def too_high(c: Sequence[Constituent], z0: Decimal, times: Sequence[datetime]) -> list[Decimal]:
        heights = [Decimal("0.500")] * len(times)
        heights[-1] = Decimal("1000.000")  # outside decimal(5,3): the insert of the points fails
        return heights

    assert tide_tick(worker, NOW + timedelta(hours=24), heights=too_high) is None
    runs = tide_runs(root)
    assert [r["id"] for r in runs] == [first] and runs[0]["points"] == 121


def test_no_horizon_setting_writes_nothing(root: Any, worker: WorkerConnection) -> None:
    onboard(root)
    with root.cursor() as cursor:
        cursor.execute("DELETE FROM port_settings WHERE setting_key = 'tide_horizon_days'")
    root.commit()
    assert tide_tick(worker, NOW) is None
    assert tide_runs(root) == []


def test_a_new_active_set_without_a_z0_file_is_refused(root: Any, worker: WorkerConnection) -> None:
    onboard(root)
    tide_tick(worker, NOW)
    with root.cursor() as cursor:
        cursor.execute("UPDATE tide_constituent_sets SET is_active = 0")
    root.commit()
    # A second set on the same file name is not possible (unique label), so its rows come from
    # the same CSV under another label; without a provenance file it has no Z0.
    onboard(root, label="EOT20_DAMIETTA_V1_COPY")
    assert tide_tick(worker, NOW + timedelta(hours=1)) is None  # no Z0 for the copy: refused
    assert len(tide_runs(root)) == 1


def test_missing_hours_are_computed_on_demand_for_a_run(
    root: Any, worker: WorkerConnection
) -> None:
    onboard(root)
    daily = tide_tick(worker, NOW)
    # Covered by the daily run: its id, nothing written.
    assert ensure_tide(worker, NOW, NOW + timedelta(hours=72), NOW) == daily
    worker.commit()
    assert len(tide_runs(root)) == 1
    # Not covered (168 h from tomorrow): a new run covering the whole request horizon.
    start = NOW + timedelta(days=1)
    new = ensure_tide(worker, start, start + timedelta(hours=168), NOW)
    worker.commit()
    assert new != daily
    run = tide_runs(root)[-1]
    assert run["horizon_start"] == datetime(2026, 12, 8, 13)
    assert run["horizon_end"] == datetime(2026, 12, 15, 14)
    assert run["points"] == 170


def test_on_demand_without_an_active_set_is_a_configuration_error(
    root: Any, worker: WorkerConnection
) -> None:
    with pytest.raises(ConfigurationError, match="active tide constituent set"):
        ensure_tide(worker, NOW, NOW + timedelta(hours=72), NOW)


def test_the_stored_points_reproduce_the_model_on_the_fixed_period(
    root: Any, worker: WorkerConnection
) -> None:
    """CI check (criterion 3): stored heights = EOT20 model prediction + Z0 within the bound."""
    set_id = onboard(root)
    start = datetime(2026, 1, 1, tzinfo=UTC)
    run_id = ensure_tide(worker, start, start + timedelta(days=30), NOW)
    worker.commit()
    stored = points(root, run_id)
    assert len(stored) == 721
    times = [t.replace(tzinfo=UTC) for t, _ in stored]
    grid = as_datetime64(times)
    record = json.loads(MODEL_CELL.read_text(encoding="utf-8"))
    hc = {n: complex(re, im) for n, (re, im) in record["harmonic_constants"].items()}
    model = predict_harmonics(hc, grid) + Z0
    bound = rounding_bound(read_constituents(worker, set_id), grid) + 0.0005
    heights = np.array([float(h) for _, h in stored])
    assert np.all(np.abs(heights - model) <= bound + 1e-12)
