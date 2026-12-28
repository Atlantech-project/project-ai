"""A7 demand and peak congestion against MySQL as `w_part1` (AI-047). Values are SYNTHETIC."""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pymysql
import pytest

from common.config import WorkerPart, load_env_settings
from common.db.connection import WorkerConnection, connect_worker, dispose_engines, transaction
from common.db.repository import WorkerRepository
from common.registry import ArtifactStore
from part1.demand import (
    Period,
    forecast,
    read_context,
    resolve_scorer,
    slot_rows,
    slots_covering,
)
from tests.support.port_db import PortDatabase, seed_row

pytestmark = pytest.mark.integration

T0 = datetime(2026, 12, 28, 6, tzinfo=UTC)
HOUR = timedelta(hours=1)
HORIZON = Period(T0, T0 + 6 * HOUR)
TABLES = (
    "demand_forecast_slots",
    "feasible_windows",
    "entry_window_proposals",
    "berthing_requests",
    "berths",
)


def clear(conn: pymysql.connections.Connection[Any]) -> None:
    with conn.cursor() as cursor:
        cursor.execute("SET foreign_key_checks = 0")
        for table in TABLES:
            cursor.execute(f"DELETE FROM `{table}`")  # noqa: S608
    conn.commit()


@pytest.fixture
def root(port_db: PortDatabase) -> Iterator[pymysql.connections.Connection[Any]]:
    conn = port_db.root()
    clear(conn)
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
        dispose_engines()


def sql(value: datetime) -> str:
    return value.strftime("%Y-%m-%d %H:%M:%S")


def berth(root: Any, code: str, status: str = "ACTIVE") -> None:
    seed_row(root, "berths", code=code, length=300, max_vessel_loa=280, status=status)


def request(root: Any, vessel_id: int, eta: datetime, status: str = "CUSTOMS_APPROVED") -> int:
    return seed_row(
        root,
        "berthing_requests",
        vessel_id=vessel_id,
        requested_eta=sql(eta),
        status=status,
        block_coefficient=0.7,
        source="MANUAL",
        submitted_by=1,
    )


def confirm_window(root: Any, request_id: int, start: datetime, end: datetime) -> None:
    proposal = seed_row(root, "entry_window_proposals", berthing_request_id=request_id)
    window = seed_row(
        root,
        "feasible_windows",
        proposal_id=proposal,
        window_start=sql(start),
        window_end=sql(end),
    )
    with root.cursor() as cursor:
        cursor.execute(
            "UPDATE entry_window_proposals SET status = 'CONFIRMED', confirmed_window_id = %s, "
            "confirmed_by = 1, confirmed_at = %s WHERE id = %s",
            (window, sql(T0), proposal),
        )
    root.commit()


def seed_port(root: Any) -> int:
    """Two ACTIVE berths; returns the request being assessed."""
    berth(root, "B1")
    berth(root, "B2")
    berth(root, "B3", "MAINTENANCE")
    assessed = request(root, 1, T0)
    request(root, 2, T0 + 10 * timedelta(minutes=1))  # slot 0
    # The ETA is before the horizon, the confirmed window inside it: slot 2.
    moved = request(root, 3, T0 - 5 * HOUR, "ENTRY_WINDOW_CONFIRMED")
    confirm_window(root, moved, T0 + 2 * HOUR, T0 + 4 * HOUR)
    request(root, 4, T0 + 2 * HOUR, "PRELIMINARY_APPROVED")  # slot 2
    # Reopened: back to CUSTOMS_APPROVED, so its old window no longer holds and its ETA does (3).
    reopened = request(root, 5, T0 + 3 * HOUR)
    confirm_window(root, reopened, T0 + 5 * HOUR, T0 + 6 * HOUR)
    request(root, 6, T0 + HOUR, "SUBMITTED")  # read as a feature, never counted
    request(root, 7, T0 + HOUR, "CANCELLED")
    request(root, 8, T0 + 6 * HOUR)  # at the horizon end: outside
    return assessed


def test_the_context_holds_the_open_calls_of_the_horizon(
    root: Any, worker: WorkerConnection
) -> None:
    assessed = seed_port(root)
    ctx = read_context(worker, slots_covering(HORIZON, HOUR), as_of=T0, exclude_request_id=assessed)
    assert ctx.active_berths == 2
    assert ctx.status_counts() == {
        "CUSTOMS_APPROVED": 2,
        "ENTRY_WINDOW_CONFIRMED": 1,
        "PRELIMINARY_APPROVED": 1,
        "SUBMITTED": 1,
    }
    arrivals = [ctx.arrivals_in(slot) for slot in slots_covering(HORIZON, HOUR)]
    assert arrivals == [1, 0, 2, 1, 0, 0]


def test_the_scheduled_forecast_has_no_request_to_leave_out(
    root: Any, worker: WorkerConnection
) -> None:
    seed_port(root)
    ctx = read_context(worker, slots_covering(HORIZON, HOUR), as_of=T0)
    assert ctx.arrivals_in(Period(T0, T0 + HOUR)) == 2


def test_slots_are_written_as_aggregation_without_a_model_version(
    root: Any, worker: WorkerConnection, tmp_path: Path
) -> None:
    assessed = seed_port(root)
    with transaction(worker):
        scorer = resolve_scorer(worker, ArtifactStore(tmp_path))
        ctx = read_context(
            worker, slots_covering(HORIZON, HOUR), as_of=T0, exclude_request_id=assessed
        )
        result = forecast(scorer, slots_covering(HORIZON, HOUR), ctx)
        WorkerRepository(worker, WorkerPart.PART1).insert_many(
            "demand_forecast_slots", slot_rows(result)
        )
    assert result.peak(HORIZON) == 1.0  # slot 2: two calls on two berths
    assert result.peak([Period(T0, T0 + 2 * HOUR)]) == 0.5
    root.commit()  # a fresh snapshot
    with root.cursor() as cursor:
        cursor.execute(
            "SELECT slot_start, expected_arrivals, congestion_score, method, model_version_id "
            "FROM demand_forecast_slots ORDER BY slot_start"
        )
        rows = cursor.fetchall()
    assert [(r[1], float(r[2])) for r in rows] == [
        (1, 0.5),
        (0, 0.0),
        (2, 1.0),
        (1, 0.5),
        (0, 0.0),
        (0, 0.0),
    ]
    assert rows[0][0] == T0.replace(tzinfo=None)
    assert {(r[3], r[4]) for r in rows} == {("AGGREGATION", None)}


def test_the_edge_slots_count_every_call_due_in_them(root: Any, worker: WorkerConnection) -> None:
    """A run that starts between grid lines still forecasts its first and last slot in full."""
    offset = timedelta(minutes=20)
    request(root, 1, T0 + timedelta(minutes=5))  # in the first slot, before the horizon starts
    request(root, 2, T0 + 6 * HOUR + timedelta(minutes=40))  # in the last, after the horizon ends
    request(root, 3, T0 + 7 * HOUR)  # after the last slot
    slots = slots_covering(Period(T0 + offset, T0 + 6 * HOUR + offset), HOUR)
    ctx = read_context(worker, slots, as_of=T0 + offset)
    assert [ctx.arrivals_in(slot) for slot in slots] == [1, 0, 0, 0, 0, 0, 1]
