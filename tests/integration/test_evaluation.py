"""Evaluation rows against MySQL (AI-071): the code's scope rules match the schema's checks."""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any

import pymysql
import pytest

from common.config import WorkerPart, load_env_settings
from common.db.connection import WorkerConnection, connect_worker, dispose_engines
from common.db.repository import WorkerRepository
from part3.evaluation import (
    DatasetType,
    EvaluationMetric,
    MetricName,
    OverrideCounts,
    mae_metric,
    override_counts,
    override_rate_metric,
    write_metrics,
)
from tests.support.port_db import PortDatabase, seed_row

pytestmark = pytest.mark.integration

TRAINED = datetime(2026, 11, 1)  # noqa: DTZ001 - MySQL DATETIME holds UTC without an offset
START = datetime(2026, 11, 1, tzinfo=UTC)
END = START + timedelta(days=7)


@pytest.fixture(autouse=True)
def fresh_sessions() -> Iterator[None]:
    yield
    dispose_engines()


@pytest.fixture
def root(port_db: PortDatabase) -> Iterator[pymysql.connections.Connection[Any]]:
    conn = port_db.root()
    try:
        yield conn
    finally:
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM `recommendation_overrides`")
                cursor.execute("DELETE FROM `operational_plans`")
                cursor.execute("DELETE FROM `recommendation_options`")
                cursor.execute("DELETE FROM `recommendations`")
                cursor.execute("DELETE FROM `evaluation_metrics`")
                cursor.execute("DELETE FROM `ml_model_versions`")
                cursor.execute("DELETE FROM `ml_models`")
            conn.commit()
        finally:
            conn.close()


@pytest.fixture
def worker(port_db: PortDatabase, root: Any) -> Iterator[WorkerConnection]:
    settings = load_env_settings(port_db.worker_env(WorkerPart.PART3), WorkerPart.PART3)
    connection = connect_worker(settings)
    try:
        yield connection
    finally:
        connection.rollback()
        connection.close()


def test_rows_are_stored_with_their_scope(root: Any, worker: WorkerConnection) -> None:
    model = seed_row(root, "ml_models", model_key="M2_SERVICE_TIME", algorithm_family="LightGBM")
    version = seed_row(
        root,
        "ml_model_versions",
        ml_model_id=model,
        version_no=1,
        status="CHALLENGER",
        artifact_path="M2_SERVICE_TIME/v1/model.bin",
        trained_at=TRAINED,
    )
    root.commit()
    now = END + timedelta(hours=1)
    mae = mae_metric(version, [10.0, 8.0], [12.0, 7.0], DatasetType.ROLLING, (START, END), now)
    assert mae is not None
    # A system-level row of a metric whose definition is still open (R9): shape only, test value.
    system = EvaluationMetric(
        MetricName.WAIT_TIME, DatasetType.PRODUCTION, Decimal("12.5"), START, END, now
    )
    write_metrics(WorkerRepository(worker, WorkerPart.PART3), [mae, system])
    worker.commit()

    with root.cursor() as cursor:
        cursor.execute(
            "SELECT metric_name, model_version_id, metric_value FROM evaluation_metrics ORDER BY id"
        )
        assert cursor.fetchall() == (
            ("MAE", version, Decimal("1.50000")),
            ("WAIT_TIME", None, Decimal("12.50000")),
        )


def test_the_schema_refuses_what_the_code_refuses(root: Any) -> None:
    """chk_em_scope in MySQL: an MAE row without a model version is refused."""
    with root.cursor() as cursor:
        with pytest.raises(pymysql.err.OperationalError, match="chk_em_scope"):
            cursor.execute(
                "INSERT INTO evaluation_metrics (metric_name, dataset_type, metric_value,"
                " period_start, period_end, computed_at) VALUES ('MAE', 'ROLLING', 1,"
                " '2026-11-01', '2026-11-08', '2026-11-08')"
            )
    root.rollback()


# OVERRIDE_RATE, proposed definition R9 (not approved). MySQL DATETIME holds UTC without an offset.
CONFIRMED = datetime(2026, 11, 3, 12)  # noqa: DTZ001


def _version(root: Any, request: int, **values: object) -> tuple[int, int]:
    """One recommendation version of a request with one option: (recommendation id, option id)."""
    values = {"status": "REPLACED", "source": "AI"} | values
    version = seed_row(root, "recommendations", berthing_request_id=request, **values)
    option = seed_row(root, "recommendation_options", recommendation_id=version, option_rank=1)
    return version, option


def _plan(
    root: Any,
    request: int,
    version: tuple[int, int],
    confirmed_at: datetime = CONFIRMED,
    status: str = "CONFIRMED",
) -> None:
    seed_row(
        root,
        "operational_plans",
        berthing_request_id=request,
        recommendation_id=version[0],
        recommendation_option_id=version[1],
        status=status,
        confirmed_at=confirmed_at,
    )


def _override(root: Any, version: tuple[int, int], at: datetime) -> None:
    seed_row(
        root,
        "recommendation_overrides",
        recommendation_option_id=version[1],
        component_type="BERTH",
        original_berth_id=1,
        override_berth_id=2,
        overridden_at=at,
    )


HOUR = timedelta(hours=1)


def test_override_rate_from_hand_counted_plans(root: Any, worker: WorkerConnection) -> None:
    # Request 1: no override. Not overridden.
    _plan(root, 1, _version(root, 1))
    # Request 2: the override sits on an earlier version than the confirmed one. Overridden.
    earlier = _version(root, 2)
    _override(root, earlier, CONFIRMED - HOUR)
    _plan(root, 2, _version(root, 2, status="CONFIRMED"))
    # Request 3: overridden only after the confirmation. Not overridden.
    late = _version(root, 3)
    _override(root, late, CONFIRMED + HOUR)
    _plan(root, 3, late)
    # Request 4: a FIFO plan with an override. Left out of both counts.
    fifo = _version(root, 4, source="FIFO")
    _override(root, fifo, CONFIRMED - HOUR)
    _plan(root, 4, fifo)
    # Request 5: overridden but never confirmed. Left out of both counts.
    _override(root, _version(root, 5), CONFIRMED - HOUR)

    counts = override_counts(worker, (START, END))
    assert counts == OverrideCounts(overridden=1, confirmed=3)

    metric = override_rate_metric(counts, (START, END), END + HOUR)
    assert metric is not None
    write_metrics(WorkerRepository(worker, WorkerPart.PART3), [metric])
    worker.commit()
    with root.cursor() as cursor:
        cursor.execute(
            "SELECT metric_name, dataset_type, model_version_id, metric_value"
            " FROM evaluation_metrics"
        )
        assert cursor.fetchall() == (("OVERRIDE_RATE", "PRODUCTION", None, Decimal("0.33333")),)


def test_override_counts_e1_later_plan_status_does_not_matter(
    root: Any, worker: WorkerConnection
) -> None:
    _plan(root, 1, _version(root, 1), status="CANCELLED")
    _plan(root, 2, _version(root, 2), status="COMPLETED")
    assert override_counts(worker, (START, END)) == OverrideCounts(0, 2)


def test_override_counts_e2_an_earlier_override_marks_the_re_planned_request(
    root: Any, worker: WorkerConnection
) -> None:
    first = _version(root, 1)
    _override(root, first, CONFIRMED - HOUR)
    _plan(root, 1, first, status="CANCELLED")
    _plan(root, 1, _version(root, 1), confirmed_at=CONFIRMED + HOUR)
    assert override_counts(worker, (START, END)) == OverrideCounts(2, 2)


def test_override_counts_e3_several_overrides_count_once(
    root: Any, worker: WorkerConnection
) -> None:
    first, second = _version(root, 1), _version(root, 1)
    for version in (first, first, second):
        _override(root, version, CONFIRMED - HOUR)
    _plan(root, 1, second)
    assert override_counts(worker, (START, END)) == OverrideCounts(1, 1)


def test_override_counts_e4_an_override_in_the_confirmation_second_counts(
    root: Any, worker: WorkerConnection
) -> None:
    same, after = _version(root, 1), _version(root, 2)
    _override(root, same, CONFIRMED)
    _override(root, after, CONFIRMED + timedelta(seconds=1))
    _plan(root, 1, same)
    _plan(root, 2, after)
    assert override_counts(worker, (START, END)) == OverrideCounts(1, 2)


def test_override_counts_period_includes_its_start_and_not_its_end(
    root: Any, worker: WorkerConnection
) -> None:
    start, end = START.replace(tzinfo=None), END.replace(tzinfo=None)
    second = timedelta(seconds=1)
    for request, at in enumerate((start - second, start, end - second, end), start=1):
        _plan(root, request, _version(root, request), confirmed_at=at)
    assert override_counts(worker, (START, END)) == OverrideCounts(0, 2)


def test_override_counts_without_plans_gives_no_metric(worker: WorkerConnection) -> None:
    counts = override_counts(worker, (START, END))
    assert counts == OverrideCounts(0, 0)
    assert override_rate_metric(counts, (START, END), END) is None
