"""The Part 3 scheduler against MySQL and Redis (AI-073): the lock, rollback and no metric rows."""

import json
import signal
import threading
from collections.abc import Callable, Iterator, Sequence
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

import pymysql
import pytest
import redis

from common.config import PortSettings, WorkerPart, load_env_settings
from common.db.connection import WorkerConnection, connect_worker, core_of, dispose_engines
from common.db.repository import WorkerRepository
from common.runtime.envelope import load_schemas
from common.runtime.runs import Connection
from common.runtime.worker import AI_RESULTS_QUEUE, connect_redis
from part3.evaluation import DatasetType, EvaluationMetric, MetricName, write_metrics
from part3.scheduler import loop
from part3.scheduler.lock import evaluation_lock
from part3.scheduler.loop import CRON_KEY, EVALUATION_STEPS, EvaluationScheduler, Step
from tests.support.port_db import PortDatabase, seed_row
from tests.support.services import ServiceSettings

pytestmark = pytest.mark.integration

SCHEMAS = load_schemas(Path(__file__).resolve().parents[2] / "docs" / "ref" / "ai-payloads")
START = datetime(2026, 11, 2, tzinfo=UTC)
SLOT = START + timedelta(hours=2)
WAIT = 20
TABLES = (
    "recommendation_overrides",
    "operational_plans",
    "recommendation_options",
    "recommendations",
    "evaluation_metrics",
)


@pytest.fixture
def root(port_db: PortDatabase) -> Iterator[pymysql.connections.Connection[Any]]:
    conn = port_db.root()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM port_settings WHERE setting_key = %s", (CRON_KEY,))
        seed_row(
            conn,
            "port_settings",
            setting_key=CRON_KEY,
            setting_value="0 2 * * *",
            value_type="STRING",
        )
        conn.commit()
        yield conn
    finally:
        dispose_engines()
        try:
            conn.rollback()
            with conn.cursor() as cursor:
                for table in TABLES:
                    cursor.execute(f"DELETE FROM `{table}`")  # noqa: S608 - fixed names
                cursor.execute("DELETE FROM port_settings WHERE setting_key = %s", (CRON_KEY,))
            conn.commit()
        finally:
            conn.close()


@pytest.fixture
def connect(port_db: PortDatabase, root: Any) -> Callable[[], WorkerConnection]:
    settings = load_env_settings(port_db.worker_env(WorkerPart.PART3), WorkerPart.PART3)
    return lambda: connect_worker(settings)


@pytest.fixture
def results(service_settings: ServiceSettings) -> Iterator[redis.Redis]:
    client = connect_redis(service_settings.redis_url)
    client.delete(AI_RESULTS_QUEUE)
    yield client
    client.delete(AI_RESULTS_QUEUE)
    client.close()


def messages(client: redis.Redis) -> list[dict[str, Any]]:
    raw: Any = client.lrange(AI_RESULTS_QUEUE, 0, -1)
    return [json.loads(item) for item in raw]


def scheduler(connect: Any, results: redis.Redis, *steps: Step) -> EvaluationScheduler:
    return EvaluationScheduler(connect, results, SCHEMAS, START, steps)


def count_metrics(root: Any) -> int:
    root.rollback()
    with root.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM evaluation_metrics")
        return int(cursor.fetchone()[0])


def store_a_metric(connection: Connection, _s: PortSettings, now: datetime) -> Sequence[int]:
    # Shape only, a test value: WAIT_TIME has no approved definition (R9).
    row = EvaluationMetric(
        MetricName.WAIT_TIME, DatasetType.PRODUCTION, Decimal("1"), START, SLOT, now
    )
    write_metrics(WorkerRepository(connection, WorkerPart.PART3), [row])
    return ()


def test_a_second_scheduler_cannot_overlap_a_running_evaluation(
    connect: Any, results: redis.Redis
) -> None:
    entered, finish = threading.Event(), threading.Event()
    ran: list[str] = []

    def slow(*_: object) -> Sequence[int]:
        ran.append("first")
        entered.set()
        assert finish.wait(WAIT)
        return ()

    def quick(*_: object) -> Sequence[int]:
        ran.append("second")
        return ()

    first = scheduler(connect, results, slow)
    second = scheduler(connect, results, quick)
    thread = threading.Thread(target=first.tick, args=(SLOT,))
    thread.start()
    try:
        assert entered.wait(WAIT)
        second.tick(SLOT)
        assert ran == ["first"]
        assert messages(results) == []
    finally:
        finish.set()
        thread.join(WAIT)
    assert not thread.is_alive()
    assert len(messages(results)) == 1

    second.tick(SLOT + timedelta(days=1))
    assert ran == ["first", "second"]
    assert len(messages(results)) == 2


def test_a_failed_step_rolls_back_every_row_and_frees_the_lock(
    connect: Any, results: redis.Redis, root: Any
) -> None:
    def fail(*_: object) -> Sequence[int]:
        raise RuntimeError("step failed")

    subject = scheduler(connect, results, store_a_metric, fail)
    subject.tick(SLOT)
    assert count_metrics(root) == 0
    assert [m["status"] for m in messages(results)] == ["FAILED"]

    scheduler(connect, results, store_a_metric).tick(SLOT)
    assert count_metrics(root) == 1
    assert [m["status"] for m in messages(results)] == ["FAILED", "DONE"]


def test_the_lock_outlives_a_commit_and_is_released(connect: Any) -> None:
    holder, other = connect(), connect()
    try:
        with evaluation_lock(holder) as held:
            assert held
            holder.commit()
            with evaluation_lock(other) as also_held:
                assert not also_held
        with evaluation_lock(other) as held_now:
            assert held_now
    finally:
        holder.close()
        other.close()


def test_a_killed_holder_frees_the_lock_and_its_connection_is_discarded(
    connect: Any, root: Any
) -> None:
    holder = connect()
    with evaluation_lock(holder) as held:
        assert held
        with holder.cursor() as cursor:
            cursor.execute("SELECT CONNECTION_ID()")
            session = cursor.fetchone()[0]
        with root.cursor() as cursor:
            cursor.execute(f"KILL {int(session)}")
    # The release failed quietly; the dead session must not go back to the pool.
    assert core_of(holder).invalidated
    holder.close()

    other = connect()
    try:
        with evaluation_lock(other) as held_now:
            assert held_now
    finally:
        other.close()


def test_a_scheduled_run_writes_no_override_rate(
    connect: Any, results: redis.Redis, root: Any
) -> None:
    """Ruling of 2026-12-30: not before R9 is approved, even with data that would give a value."""
    confirmed = (SLOT - timedelta(hours=1)).replace(tzinfo=None)
    version = seed_row(
        root, "recommendations", berthing_request_id=1, status="CONFIRMED", source="AI"
    )
    option = seed_row(root, "recommendation_options", recommendation_id=version, option_rank=1)
    seed_row(
        root,
        "recommendation_overrides",
        recommendation_option_id=option,
        component_type="BERTH",
        original_berth_id=1,
        override_berth_id=2,
        overridden_at=confirmed,
    )
    seed_row(
        root,
        "operational_plans",
        berthing_request_id=1,
        recommendation_id=version,
        recommendation_option_id=option,
        status="CONFIRMED",
        confirmed_at=confirmed,
    )
    root.commit()

    scheduler(connect, results, *EVALUATION_STEPS).tick(SLOT)
    assert [m["outcome"] for m in messages(results)] == ["EVALUATED"]
    assert count_metrics(root) == 0


def test_a_missing_cadence_fails_with_configuration_error(
    connect: Any, results: redis.Redis, root: Any
) -> None:
    with root.cursor() as cursor:
        cursor.execute("DELETE FROM port_settings WHERE setting_key = %s", (CRON_KEY,))
    root.commit()
    subject = scheduler(connect, results, store_a_metric)
    subject.tick(SLOT)
    subject.tick(SLOT + timedelta(minutes=1))
    sent = messages(results)
    assert [(m["status"], m["error_category"]) for m in sent] == [("FAILED", "CONFIGURATION_ERROR")]
    assert count_metrics(root) == 0


def test_the_worker_starts_ticks_and_stops_with_its_own_account(
    port_db: PortDatabase, results: redis.Redis, root: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    ticks: list[datetime] = []

    def one_tick(tick: Any, *, clock: Any, wait: Any) -> None:
        ticks.append(clock())
        tick(ticks[0])
        signal.raise_signal(signal.SIGTERM)
        assert wait(0)

    monkeypatch.setattr(loop, "run_loop", one_tick)
    before = {name: signal.getsignal(name) for name in (signal.SIGTERM, signal.SIGINT)}
    try:
        assert loop.main(port_db.worker_env(WorkerPart.PART3)) == 0
    finally:
        for name, handler in before.items():
            signal.signal(name, handler)
    assert len(ticks) == 1
    assert messages(results) == []  # a valid cadence, and nothing due at the start
