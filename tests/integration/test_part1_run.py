"""The PART1_RUN handler end to end (AI-048): real runtime, MySQL and Redis, as `w_part1`.

The port and every limit are SYNTHETIC (`tests/support/part1_run.py`). The forecast is the
Open-Meteo answer recorded on 2026-12-07 (AI-020) and the tide is computed from the committed EOT20
set (AI-042). Expected windows are worked out here from the raw recording with plain arithmetic,
not with the code under test.
"""

import json
from collections.abc import Callable, Iterator, Mapping, Sequence
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any, Final

import pymysql
import pytest
import redis

from common.config import WorkerPart, load_env_settings
from common.db.connection import connect_worker, dispose_engines
from common.runtime.worker import AI_RESULTS_QUEUE, connect_redis
from part1.feasibility import (
    AssessmentScope,
    Category,
    CodeRegistry,
    Comparator,
    ConstraintType,
    SafetyConstraint,
    Series,
    assess,
)
from part1.run import job
from part1.run.assessment import environment_steps
from part1.run.inputs import read_forecast
from part1.surge.residual import read_tide, surge_series, value_at
from tests.support.part1_env import FIXTURES, seed_forecast_run
from tests.support.part1_run import NOW, TERMINAL, Part1Port, clear
from tests.support.port_db import PortDatabase, seed_row
from tests.support.services import ServiceSettings

pytestmark = pytest.mark.integration

STEP: Final = timedelta(minutes=30)
HOUR: Final = timedelta(hours=1)
GRID: Final = [datetime(2026, 12, 7, 13, 30, tzinfo=UTC) + i * STEP for i in range(144)]
Z0: Final = 0.243  # mean sea level above LAT at Damietta (AI-021)
KMH_PER_KNOT: Final = 1.852
NOTHING: Final = {
    "entry_window_proposals": 0,
    "feasible_windows": 0,
    "blocked_periods": 0,
    "demand_forecast_slots": 0,
    "forecast_runs": 0,
    "tide_prediction_runs": 0,
}
Spans = list[tuple[datetime, datetime]]


@pytest.fixture
def root(port_db: PortDatabase) -> Iterator[pymysql.connections.Connection[Any]]:
    conn = port_db.root()
    clear(conn)
    try:
        yield conn
    finally:
        dispose_engines()
        clear(conn)
        conn.close()


@pytest.fixture
def queues(service_settings: ServiceSettings) -> Iterator[redis.Redis]:
    client = connect_redis(service_settings.redis_url)
    client.delete(AI_RESULTS_QUEUE)
    try:
        yield client
    finally:
        client.delete(AI_RESULTS_QUEUE)
        client.close()


@pytest.fixture
def port(root: Any, port_db: PortDatabase, queues: redis.Redis, tmp_path: Path) -> Part1Port:
    return Part1Port(root, port_db, queues, tmp_path)


# --- The recording, read without the code under test ---


def recorded(kind: str, name: str) -> dict[datetime, float]:
    path = FIXTURES / f"openmeteo_{kind}_damietta_2026-12-07.json"
    hourly = json.loads(path.read_text(encoding="utf-8"))["hourly"]
    times = [datetime.fromisoformat(t).replace(tzinfo=UTC) for t in hourly["time"]]
    return dict(zip(times, hourly[name], strict=True))


def at(values: Mapping[datetime, float], moment: datetime) -> float:
    hour = moment.replace(minute=0)
    if moment == hour:
        return values[hour]
    return (values[hour] + values[hour + HOUR]) / 2  # the grid has only :00 and :30


def spans(usable: Sequence[bool]) -> tuple[Spans, Spans]:
    """(windows of at least an hour, blocked periods) from which marks pass."""
    steps = [a and b for a, b in zip(usable, usable[1:], strict=False)]
    found: dict[bool, Spans] = {True: [], False: []}
    first = 0
    for i in range(1, len(steps) + 1):
        if i == len(steps) or steps[i] != steps[first]:
            found[steps[first]].append((GRID[first], GRID[i]))
            first = i
    return [w for w in found[True] if w[1] - w[0] >= HOUR], found[False]


def assert_failed(port: Part1Port, run: int, category: str, *, retries: int = 0) -> None:
    assert port.run_row(run) == ("FAILED", None, retries, None)
    [message] = port.completions()
    assert (message["status"], message["outcome"], message["error_category"]) == (
        "FAILED",
        None,
        category,
    )
    assert message["entry_window_proposal_id"] is None
    assert port.counts() == NOTHING


# --- The three outcomes ---


def test_windows_found_stores_every_row_and_sends_the_proposal_id(port: Part1Port) -> None:
    port.limit("MAX_WAVE_HEIGHT_M", "1")
    waves = recorded("marine", "wave_height")
    windows, blocked = spans([at(waves, m) <= 1 for m in GRID])
    assert windows and blocked  # the recording crosses the limit

    request = port.request()
    run = port.send(request)
    status, outcome, retries, proposal = port.run_row(run)
    assert (status, outcome, retries) == ("DONE", "WINDOWS_FOUND", 0)
    assert port.windows(proposal) == windows
    assert port.blocked(proposal) == [(a, b, "MAX_WAVE_HEIGHT_M") for a, b in blocked]

    [(forecast, tide, bias, state, generated, peak)] = port.fetch(
        "SELECT forecast_run_id, tide_prediction_run_id, bias_correction_version_id, status, "
        "generated_at, peak_congestion_score FROM entry_window_proposals WHERE id = %s",
        proposal,
    )
    [(pull, pull_type, owner)] = port.fetch(
        "SELECT id, pull_type, berthing_request_id FROM forecast_runs"
    )
    [(tide_run,)] = port.fetch("SELECT id FROM tide_prediction_runs")
    assert (forecast, tide, bias, state) == (pull, tide_run, None, "PROPOSED")
    assert (pull_type, owner) == ("ON_DEMAND", request)
    assert generated == NOW.replace(tzinfo=None)
    assert peak == Decimal("0.000")  # no other open request
    assert port.fetch("SELECT DISTINCT confidence FROM feasible_windows") == ((None,),)  # DEC-25
    slots = port.fetch("SELECT method, model_version_id FROM demand_forecast_slots")
    assert len(slots) == 73 and set(slots) == {("AGGREGATION", None)}

    [message] = port.completions()
    assert (message["status"], message["outcome"]) == ("DONE", "WINDOWS_FOUND")
    assert (message["run_id"], message["entry_window_proposal_id"]) == (run, proposal)


def test_no_feasible_window_stores_a_proposal_with_blocked_periods_only(port: Part1Port) -> None:
    port.limit("MAX_WAVE_HEIGHT_M", "0.1")  # below every recorded wave
    run = port.send(port.request())
    status, outcome, _, proposal = port.run_row(run)
    assert (status, outcome) == ("DONE", "NO_FEASIBLE_WINDOW")
    assert port.windows(proposal) == []
    assert port.blocked(proposal) == [(GRID[0], GRID[-1], "MAX_WAVE_HEIGHT_M")]
    [(peak, state)] = port.fetch(
        "SELECT peak_congestion_score, status FROM entry_window_proposals WHERE id = %s", proposal
    )
    assert (peak, state) == (None, "PROPOSED")
    [message] = port.completions()
    assert (message["outcome"], message["entry_window_proposal_id"]) == (outcome, proposal)


def test_no_usable_data_is_env_data_unavailable_without_a_proposal(port: Part1Port) -> None:
    port.providers_up = False
    run = port.send(port.request())
    assert port.run_row(run) == ("DONE", "ENV_DATA_UNAVAILABLE", 0, None)
    # The failed pull itself is recorded (CT-15).
    assert port.counts() == NOTHING | {"forecast_runs": 1}
    assert port.fetch("SELECT status FROM forecast_runs") == (("FAILED",),)
    [message] = port.completions()
    assert (message["status"], message["outcome"]) == ("DONE", "ENV_DATA_UNAVAILABLE")
    assert message["entry_window_proposal_id"] is None


def test_the_berth_clearance_follows_the_real_sea_level(port: Part1Port) -> None:
    # Berth 11 m, draft 10 m, minimum 1 m: usable while sea level (tide + surge) is at least 0 LAT.
    port.sql("UPDATE berths SET water_depth = 11")
    level = recorded("marine", "sea_level_height_msl")
    windows, blocked = spans([at(level, m) + Z0 >= 0 for m in GRID])
    assert windows and blocked
    _, outcome, _, proposal = port.run_row(port.send(port.request()))
    assert outcome == "WINDOWS_FOUND"
    assert port.windows(proposal) == windows
    assert port.blocked(proposal) == [(a, b, "MIN_UKC_M") for a, b in blocked]


def test_the_peak_is_the_busiest_slot_of_the_windows_without_the_vessel_itself(
    port: Part1Port,
) -> None:
    def peak(request: int) -> Decimal | None:
        _, _, _, proposal = port.run_row(port.send(request))
        score: Decimal | None
        [(score,)] = port.fetch(
            "SELECT peak_congestion_score FROM entry_window_proposals WHERE id = %s", proposal
        )
        return score

    # One ACTIVE berth and every vessel due at 2026-12-08 06:00, inside the only window.
    request = port.request()
    assert peak(request) == Decimal("0.000")
    port.request()
    assert peak(request) == Decimal("1.000")


# --- Data sources ---


def seed_points(port: Part1Port, run: int, first: datetime, hours: int, **values: object) -> None:
    readings = {"wind_speed": 10, "wave_height": 1, "current_speed": 0, "sea_level": 0} | values
    names = ", ".join(readings)
    marks = ", ".join(["%s"] * len(readings))
    with port.root.cursor() as cursor:
        cursor.executemany(
            f"INSERT INTO environment_forecast_points (forecast_run_id, valid_at, {names}) "  # noqa: S608
            f"VALUES (%s, %s, {marks})",
            [
                (run, (first + i * HOUR).strftime("%Y-%m-%d %H:%M:%S"), *readings.values())
                for i in range(hours)
            ],
        )
    port.root.commit()


def test_stored_data_stands_in_and_is_the_proposals_data_version(port: Part1Port) -> None:
    port.providers_up = False
    stored = seed_forecast_run(
        port.root,
        pulled_at="2026-12-07 03:10:00",
        horizon_start="2026-12-07 00:00:00",
        horizon_end="2026-12-12 23:00:00",
    )
    seed_points(port, stored, datetime(2026, 12, 7), 144)
    _, outcome, _, proposal = port.run_row(port.send(port.request()))
    assert outcome == "WINDOWS_FOUND"
    used = port.fetch("SELECT forecast_run_id FROM entry_window_proposals WHERE id = %s", proposal)
    assert used == ((stored,),)


def manual_run(port: Part1Port, request: int, **values: object) -> int:
    run = seed_row(
        port.root,
        "forecast_runs",
        source="MANUAL",
        pull_type="MANUAL",
        provider_rank="MANUAL",
        berthing_request_id=request,
        submitted_by=1,
        status="SUCCESS",
        pulled_at="2026-12-07 13:00:00",
        horizon_start="2026-12-07 13:00:00",
        horizon_end="2026-12-10 14:00:00",
        wind_speed_unit="KNOTS",
        current_speed_unit="KNOTS",
        visibility_unit="METRES",
    )
    seed_points(port, run, datetime(2026, 12, 7, 13), 74, **values)
    return run


def test_manual_data_is_used_without_asking_a_provider(port: Part1Port) -> None:
    def refuse() -> None:
        raise AssertionError("a MANUAL_DATA run asked a provider")

    port.during_pull = refuse
    request = port.request()
    manual = manual_run(port, request)
    run = port.send(request, reason="MANUAL_DATA", manual_forecast_run_id=manual)
    _, outcome, _, proposal = port.run_row(run)
    assert outcome == "WINDOWS_FOUND"
    assert port.windows(proposal) == [(GRID[0], GRID[-1])]
    used = port.fetch("SELECT forecast_run_id FROM entry_window_proposals WHERE id = %s", proposal)
    assert used == ((manual,),)
    assert port.counts()["forecast_runs"] == 1


def test_manual_data_passes_the_same_limits(port: Part1Port) -> None:
    request = port.request()
    manual = manual_run(port, request, wind_speed=30)  # the limit is 25 kn
    run = port.send(request, reason="MANUAL_DATA", manual_forecast_run_id=manual)
    _, outcome, _, proposal = port.run_row(run)
    assert outcome == "NO_FEASIBLE_WINDOW"
    assert port.blocked(proposal) == [(GRID[0], GRID[-1], "MAX_WIND_KN")]


def test_manual_data_without_sea_level_is_env_data_unavailable(port: Part1Port) -> None:
    request = port.request()
    manual = manual_run(port, request, sea_level=None)
    run = port.send(request, reason="MANUAL_DATA", manual_forecast_run_id=manual)
    assert port.run_row(run) == ("DONE", "ENV_DATA_UNAVAILABLE", 0, None)
    assert port.counts()["entry_window_proposals"] == 0


def test_a_manual_run_of_another_request_is_refused(port: Part1Port) -> None:
    other = manual_run(port, port.request())
    run = port.send(port.request(), reason="MANUAL_DATA", manual_forecast_run_id=other)
    assert port.run_row(run) == ("FAILED", None, 0, None)
    [message] = port.completions()
    assert message["error_category"] == "PRECONDITION_FAILED"
    assert port.counts() == NOTHING | {"forecast_runs": 1}  # the Backend's own MANUAL row


# --- Retries ---


def failing_after_the_writes(monkeypatch: pytest.MonkeyPatch, failures: int) -> list[int]:
    """Make the first `failures` attempts raise once every row is inserted."""
    real: Callable[..., int] = job.write
    attempts: list[int] = []

    def write(*args: Any) -> int:
        proposal = real(*args)
        attempts.append(proposal)
        if len(attempts) <= failures:
            raise RuntimeError("SYNTHETIC technical failure")
        return proposal

    monkeypatch.setattr(job, "write", write)
    return attempts


def test_a_repeating_failure_is_retried_three_times_then_failed(
    port: Part1Port, monkeypatch: pytest.MonkeyPatch
) -> None:
    attempts = failing_after_the_writes(monkeypatch, failures=99)
    run = port.send(port.request())
    assert len(attempts) == 4  # the first attempt and part1_max_retries = 3
    assert_failed(port, run, "INTERNAL_ERROR", retries=3)


def test_a_failure_that_clears_leaves_only_the_last_attempts_rows(
    port: Part1Port, monkeypatch: pytest.MonkeyPatch
) -> None:
    attempts = failing_after_the_writes(monkeypatch, failures=1)
    run = port.send(port.request())
    assert port.run_row(run) == ("DONE", "WINDOWS_FOUND", 1, attempts[1])
    counts = port.counts()
    assert (counts["entry_window_proposals"], counts["forecast_runs"]) == (1, 1)
    assert len(port.completions()) == 1


# --- Earlier and replaced runs (DEC-08: the Backend writes REPLACED) ---


def test_a_recompute_names_its_own_proposal_and_leaves_the_earlier_rows_to_the_backend(
    port: Part1Port,
) -> None:
    request = port.request()
    first = port.send(request)
    old = port.run_row(first)[3]
    # The Backend replaces the previous run when it enqueues the new one.
    port.sql("UPDATE part1_runs SET status = 'REPLACED' WHERE id = %s", first)
    second = port.send(request, reason="RECOMPUTE")
    status, outcome, _, new = port.run_row(second)
    assert (status, outcome) == ("DONE", "WINDOWS_FOUND") and new != old
    assert port.run_row(first)[0] == "REPLACED"
    states = port.fetch("SELECT id, status FROM entry_window_proposals ORDER BY id")
    assert states == ((old, "PROPOSED"), (new, "PROPOSED"))
    # C-06 names the new proposal, which is what lets the Backend replace the old one.
    assert [m["entry_window_proposal_id"] for m in port.completions()] == [old, new]


def test_a_run_replaced_while_it_works_writes_and_sends_nothing(port: Part1Port) -> None:
    request = port.request()
    run = port.queue_run(request)
    port.during_pull = lambda: port.sql(
        "UPDATE part1_runs SET status = 'REPLACED' WHERE id = %s", run
    )
    port.send(request, run)
    assert port.run_row(run) == ("REPLACED", None, 0, None)
    assert port.counts() == NOTHING
    assert port.completions() == []


def test_a_redelivered_message_is_ignored(port: Part1Port) -> None:
    request = port.request()
    run = port.send(request)
    before = port.counts()
    port.send(request, run)
    assert port.counts() == before
    assert len(port.completions()) == 1


# --- Discarded runs ---


def test_a_request_no_longer_customs_approved_is_discarded_unread(port: Part1Port) -> None:
    def refuse() -> None:
        raise AssertionError("a discarded run asked a provider")

    port.during_pull = refuse
    run = port.send(port.request(status="ENTRY_WINDOW_CONFIRMED"))
    assert_failed(port, run, "PRECONDITION_FAILED")


@pytest.mark.parametrize("providers_up", [True, False])
def test_a_request_that_leaves_customs_approved_during_the_run_is_discarded(
    port: Part1Port, providers_up: bool
) -> None:
    port.providers_up = providers_up  # also when the outcome would be ENV_DATA_UNAVAILABLE
    request = port.request()
    port.during_pull = lambda: port.sql(
        "UPDATE berthing_requests SET status = 'CANCELLED' WHERE id = %s", request
    )
    assert_failed(port, port.send(request), "PRECONDITION_FAILED")


# --- Configuration ---


@pytest.mark.parametrize(
    "statement",
    [
        "DELETE FROM port_settings WHERE setting_key = 'part1_assessment_horizon_hours'",
        "DELETE FROM port_settings WHERE setting_key = 'demand_slot_minutes'",
        "DELETE FROM port_settings WHERE setting_key = 'ukc_squat_cb_max'",
        "DELETE FROM port_settings WHERE setting_key = 'part1_max_interpolation_gap_minutes'",
        "UPDATE port_settings SET setting_value = '45' "
        "WHERE setting_key = 'part1_min_window_minutes'",
        # No grid of 30-minute steps in 1 hour is sure to hold a 60-minute window.
        "UPDATE port_settings SET setting_value = '1' "
        "WHERE setting_key = 'part1_assessment_horizon_hours'",
        "UPDATE port_settings SET setting_value = '0' "
        "WHERE setting_key = 'part1_assessment_horizon_hours'",
        "DELETE FROM safety_constraints",
        "UPDATE navigation_channels SET is_active = 0",
        "UPDATE navigation_channels SET depth_datum = 'MSL'",
        "UPDATE tide_constituent_sets SET is_active = 0",
    ],
)
def test_missing_or_inconsistent_configuration_fails_at_once(
    port: Part1Port, statement: str
) -> None:
    port.sql(statement)
    assert_failed(port, port.send(port.request()), "CONFIGURATION_ERROR")


# --- Channels and dangerous goods ---


def test_a_second_active_channel_too_shallow_blocks_and_an_inactive_one_does_not(
    port: Part1Port,
) -> None:
    shallow = port.add_channel("SYNTHETIC SHALLOW", "10")
    _, outcome, _, proposal = port.run_row(port.send(port.request()))
    assert outcome == "NO_FEASIBLE_WINDOW"
    assert port.blocked(proposal) == [(GRID[0], GRID[-1], "MIN_UKC_M")]
    port.sql("UPDATE navigation_channels SET is_active = 0 WHERE id = %s", shallow)
    assert port.run_row(port.send(port.request()))[1] == "WINDOWS_FOUND"


def test_a_dangerous_goods_limit_applies_to_the_active_baplie_only(port: Part1Port) -> None:
    port.limit("MAX_WIND_KN", "0.1", imdg_class="2")
    outcomes = []
    for number, status in enumerate(("ACTIVE", "REPLACED")):
        request = port.request()
        file = seed_row(
            port.root,
            "baplie_files",
            berthing_request_id=request,
            file_hash_sha256=f"{number:064x}",
            parse_status="PARSED",
            status=status,
        )
        seed_row(port.root, "container_manifest_entries", baplie_file_id=file, imdg_class="2.1")
        outcomes.append(port.run_row(port.send(request))[1])
    assert outcomes == ["NO_FEASIBLE_WINDOW", "WINDOWS_FOUND"]


def test_a_limit_of_another_terminal_does_not_apply(port: Part1Port) -> None:
    port.limit("MAX_WIND_KN", "0.1", terminal_id=TERMINAL + 1)
    assert port.run_row(port.send(port.request()))[1] == "WINDOWS_FOUND"


# --- The DEC-34 gate: A4's table on real recorded readings and the real tide ---

# (series, comparator, limit unit, SYNTHETIC limit). The limits sit inside the recorded range.
GATE_CASES: Final = [
    (Series.WIND_SPEED, "MAX_ALLOWED", "KNOTS", 6.0),
    (Series.WIND_GUST, "MAX_ALLOWED", "KNOTS", 12.0),
    (Series.VISIBILITY, "MIN_REQUIRED", "METRES", 20000.0),
    (Series.WAVE_HEIGHT, "MAX_ALLOWED", "METRES", 1.0),
    (Series.CURRENT_SPEED, "MAX_ALLOWED", "KNOTS", 0.3),
    (Series.TIDE, "MIN_REQUIRED", "METRES", 0.25),
    (Series.SURGE, "MIN_REQUIRED", "METRES", -0.35),
]


@pytest.mark.parametrize(("series", "comparator", "unit", "limit"), GATE_CASES)
def test_dec34_a4_on_the_recorded_forecast_and_the_real_tide(
    port: Part1Port, series: Series, comparator: str, unit: str, limit: float
) -> None:
    port.send(port.request())
    hours = [datetime(2026, 12, 7, 14, tzinfo=UTC) + i * HOUR for i in range(72)]

    # Expected: from the raw JSON and the stored tide heights, with plain arithmetic.
    heights = {
        t.replace(tzinfo=UTC): float(h)
        for t, h in port.fetch("SELECT valid_at, height FROM tide_prediction_points")
    }
    level = recorded("marine", "sea_level_height_msl")
    raw: dict[Series, Callable[[datetime], float]] = {
        Series.WIND_SPEED: lambda t: wind[t] / KMH_PER_KNOT,
        Series.WIND_GUST: lambda t: gust[t] / KMH_PER_KNOT,
        Series.VISIBILITY: lambda t: seen[t],
        Series.WAVE_HEIGHT: lambda t: wave[t],
        Series.CURRENT_SPEED: lambda t: current[t] / KMH_PER_KNOT,
        Series.TIDE: lambda t: heights[t],
        Series.SURGE: lambda t: round(level[t] + Z0 - heights[t], 3),
    }
    wind = recorded("forecast", "wind_speed_10m")
    gust = recorded("forecast", "wind_gusts_10m")
    seen = recorded("forecast", "visibility")
    wave = recorded("marine", "wave_height")
    current = recorded("marine", "ocean_current_velocity")
    ceiling = comparator == "MAX_ALLOWED"
    expected = [t for t in hours if (raw[series](t) > limit if ceiling else raw[series](t) < limit)]
    assert 0 < len(expected) < len(hours)  # the limit really divides the recording

    env = load_env_settings(port.port_db.worker_env(WorkerPart.PART1), WorkerPart.PART1)
    connection = connect_worker(env)
    try:
        [(forecast_run, tide_run)] = port.fetch(
            "SELECT forecast_run_id, tide_prediction_run_id FROM entry_window_proposals"
        )
        stored = read_forecast(connection, forecast_run)
        datum, tide = read_tide(connection, tide_run)
        levels = port.fetch(
            "SELECT valid_at, sea_level FROM environment_forecast_points "
            "WHERE forecast_run_id = %s",
            forecast_run,
        )
    finally:
        connection.close()
    sea = [type(tide[0])(t.replace(tzinfo=UTC), v) for t, v in levels]
    surge = [p.surge_m for p in surge_series(sea, "LAT", tide, datum, hours, HOUR)]
    assert all(value_at(tide, t, HOUR) is not None for t in hours)
    steps = environment_steps(hours, stored.samples, tide=tide, surge=surge, max_gap=HOUR)
    kind = ConstraintType(1, "SYNTHETIC_GATE", Category.ENVIRONMENTAL, unit, Comparator(comparator))
    row = SafetyConstraint(1, 1, Decimal(str(limit)), datetime(2026, 1, 1, tzinfo=UTC))
    results = assess(
        steps,
        [kind],
        [row],
        AssessmentScope(TERMINAL, 21),
        stored.units,
        registry=CodeRegistry(a4={"SYNTHETIC_GATE": series}),
    )
    assert [r.valid_at for r in results if not r.feasible] == expected
