"""The YARD_PLACEMENT handler end to end (AI-066): real runtime, MySQL and Redis, as `w_yard`.

The demo yard, the settings and the rationale template are SYNTHETIC and exist only here and in
`tests/support/yard.py`. They aren't a real terminal's layout, and no value is an approved one.
"""

import json
import logging
import uuid
from collections.abc import Iterator
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any, Final

import pymysql
import pytest
import redis

from common.config import WorkerPart, load_env_settings
from common.db.connection import connect_worker, dispose_engines
from common.db.repository import WorkerRepository
from common.runtime.envelope import load_schemas
from common.runtime.worker import AI_RESULTS_QUEUE, Worker, connect_redis
from part2.yard import job, solver
from part2.yard.solver import solve
from tests.support.port_db import PortDatabase, seed_row
from tests.support.services import ServiceSettings
from tests.support.yard import SYNTHETIC_SETTINGS, SYNTHETIC_TEMPLATE, T0

pytestmark = pytest.mark.integration

SCHEMAS: Final = Path(__file__).resolve().parents[2] / "docs" / "ref" / "ai-payloads"
TERMINAL: Final = 7
OTHER_TERMINAL: Final = 8
TABLES: Final = (
    "yard_placement_items",
    "yard_runs",
    "terminal_recommendations",
    "operational_plans",
    "recommendation_options",
    "recommendations",
    "container_manifest_entries",
    "containers",
    "container_size_types",
    "baplie_files",
    "berthing_requests",
    "vessels",
    "yard_slots",
    "yard_blocks",
    "reefer_zone_details",
    "dg_zone_allowed_classes",
    "oog_zone_details",
    "yard_zones",
    "storage_facilities",
    "rationale_templates",
    "port_settings",
    "port_profiles",
)
SIZES: Final = {
    "22G1": (20, 0, "GENERAL", 1),
    "45G1": (40, 1, "GENERAL", 2),
    "22R1": (20, 0, "REEFER", 1),
}


def _sql(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%d %H:%M:%S")


@pytest.fixture
def root(port_db: PortDatabase) -> Iterator[pymysql.connections.Connection[Any]]:
    conn = port_db.root()

    def empty() -> None:
        with conn.cursor() as cursor:
            cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
            for table in TABLES:
                cursor.execute(f"DELETE FROM `{table}`")  # noqa: S608 - fixed names
        conn.commit()

    empty()
    try:
        yield conn
    finally:
        dispose_engines()
        empty()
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


class DemoYard:
    """SYNTHETIC: a general zone (2 bays x 2 rows x 2 tiers) and a reefer zone (1 stack, 2 tiers,
    1 plug) on one container terminal."""

    def __init__(self, root: Any, port_db: PortDatabase, queues: redis.Redis) -> None:
        self.root, self.port_db, self.queues = root, port_db, queues
        self._n = 0
        seed_row(root, "port_profiles", id=1, port_code="EGDAM", timezone="Africa/Cairo")
        for key, value in SYNTHETIC_SETTINGS.items():
            seed_row(root, "port_settings", setting_key=key, setting_value=value, value_type="INT")
        self.template = seed_row(
            root,
            "rationale_templates",
            code=job.TEMPLATE_CODE,
            version=1,
            template_text=SYNTHETIC_TEMPLATE,
        )
        self.sizes = {
            code: seed_row(
                root,
                "container_size_types",
                code=code,
                length_ft=length,
                is_high_cube=high,
                type_group=group,
                teu_factor=teu,
            )
            for code, (length, high, group, teu) in SIZES.items()
        }
        self.general = self.zone(TERMINAL, "NONE", bays=2, rows=2)
        self.reefer = self.zone(TERMINAL, "REEFER", bays=1, rows=1)
        seed_row(root, "reefer_zone_details", yard_zone_id=self.reefer, total_power_plugs=1)

    def next(self) -> int:
        self._n += 1
        return self._n

    def zone(self, terminal: int, detail: str, *, bays: int, rows: int) -> int:
        yard = seed_row(
            self.root,
            "storage_facilities",
            terminal_id=terminal,
            terminal_type="CONTAINER",
            detail_kind="CONTAINER_YARD",
            code=f"SYN-Y{self.next()}",
        )
        zone = seed_row(
            self.root,
            "yard_zones",
            container_yard_id=yard,
            detail_kind="CONTAINER_YARD",
            zone_detail=detail,
            code=f"SYN-Z{self.next()}",
        )
        block = seed_row(self.root, "yard_blocks", yard_zone_id=zone, code=f"SYN-B{self.next()}")
        with self.root.cursor() as cursor:
            cursor.executemany(
                "INSERT INTO yard_slots (yard_block_id, bay, row_no, tier) VALUES (%s, %s, %s, %s)",
                [
                    (block, bay, row, tier)
                    for bay in range(1, bays + 1)
                    for row in range(1, rows + 1)
                    for tier in (1, 2)
                ],
            )
        self.root.commit()
        return zone

    def call(
        self,
        *sizes: str,
        start: datetime = T0,
        planned: bool = True,
        status: str = "PLAN_CONFIRMED",
        terminal: int = TERMINAL,
        **line: object,
    ) -> dict[str, Any]:
        """A vessel call with an ACTIVE, PARSED BAPLIE of `sizes`, and its confirmed plan."""
        n = self.next()
        vessel = seed_row(
            self.root,
            "vessels",
            name=f"SYNTHETIC VESSEL {n}",
            imo_number=f"{9000000 + n}",
            loa=200,
            beam=30,
            max_draft=12,
        )
        request = seed_row(
            self.root,
            "berthing_requests",
            vessel_id=vessel,
            requested_terminal_id=terminal,
            requested_eta=_sql(start),
            status=status,
            arrival_draft=10,
            block_coefficient=0.7,
            gross_tonnage=30000,
            deadweight_tonnes=40000,
            source="MANUAL",
            submitted_by=1,
        )
        file = seed_row(
            self.root,
            "baplie_files",
            vessel_id=vessel,
            berthing_request_id=request,
            file_hash_sha256=f"{n:064x}",
            parse_status="PARSED",
            status="ACTIVE",
        )
        made: dict[str, Any] = {"vessel": f"SYNTHETIC VESSEL {n}", "request": request, "file": file}
        made["entries"] = [self.entry(file, size, **line) for size in sizes]
        if planned:
            made |= self.plan(request, start, terminal)
        return made

    def entry(self, file: int, size: str, **line: object) -> int:
        container = seed_row(
            self.root,
            "containers",
            container_number=f"SYNU{self.next():07d}",
            size_type_id=self.sizes[size],
        )
        values = {"full_empty": "FULL", "port_of_discharge": "EGDAM", "weight_kg": 20000} | line
        return seed_row(
            self.root,
            "container_manifest_entries",
            baplie_file_id=file,
            container_id=container,
            **values,
        )

    def plan(self, request: int, start: datetime, terminal: int = TERMINAL) -> dict[str, int]:
        rec = seed_row(
            self.root,
            "recommendations",
            berthing_request_id=request,
            terminal_id=terminal,
            status="CONFIRMED",
        )
        option = seed_row(
            self.root,
            "recommendation_options",
            recommendation_id=rec,
            terminal_id=terminal,
            planned_start=_sql(start),
            planned_end=_sql(start + timedelta(hours=8)),
        )
        plan = seed_row(
            self.root,
            "operational_plans",
            berthing_request_id=request,
            recommendation_id=rec,
            recommendation_option_id=option,
            status="CONFIRMED",
        )
        yard_rec = self.yard_recommendation(rec, "YARD_REC_REQUESTED", terminal)
        return {"recommendation": rec, "plan": plan, "yard_rec": yard_rec}

    def yard_recommendation(self, rec: int, status: str, terminal: int = TERMINAL) -> int:
        return seed_row(
            self.root,
            "terminal_recommendations",
            recommendation_id=rec,
            terminal_id=terminal,
            terminal_type="CONTAINER",
            rec_type="YARD_PLACEMENT",
            lifecycle_status=status,
        )

    def hold(self, yard_rec: int, entry: int, slot: int) -> None:
        self.sql(
            "UPDATE terminal_recommendations SET lifecycle_status = 'YARD_REC_ACCEPTED' "
            "WHERE id = %s",
            yard_rec,
        )
        [(block,)] = self.fetch("SELECT yard_block_id FROM yard_slots WHERE id = %s", slot)
        seed_row(
            self.root,
            "yard_placement_items",
            terminal_recommendation_id=yard_rec,
            rec_type="YARD_PLACEMENT",
            manifest_entry_id=entry,
            yard_block_id=block,
            yard_slot_id=slot,
        )

    def slot(self, zone: int, bay: int, row: int, tier: int) -> int:
        [(found,)] = self.fetch(
            "SELECT s.id FROM yard_slots s JOIN yard_blocks b ON b.id = s.yard_block_id "
            "WHERE b.yard_zone_id = %s AND s.bay = %s AND s.row_no = %s AND s.tier = %s",
            zone,
            bay,
            row,
            tier,
        )
        return int(found)

    def container_of(self, entry: int) -> int:
        [(found,)] = self.fetch(
            "SELECT container_id FROM container_manifest_entries WHERE id = %s", entry
        )
        return int(found)

    def record(self, slot: int, container: int) -> None:
        self.sql("UPDATE yard_slots SET container_id = %s WHERE id = %s", container, slot)

    def send(self, call: dict[str, Any], run: int | None = None) -> int:
        if run is None:
            run = seed_row(
                self.root,
                "yard_runs",
                terminal_recommendation_id=call["yard_rec"],
                status="QUEUED",
            )
        message = {
            "contract_version": "1.0",
            "job_type": "YARD_PLACEMENT",
            "job_id": str(uuid.uuid4()),
            "run_id": run,
            "enqueued_at": "2027-01-09T12:00:00Z",
            "triggered_by_user_id": None,
            "payload": {
                "terminal_recommendation_id": call["yard_rec"],
                "operational_plan_id": call["plan"],
            },
        }
        settings = load_env_settings(self.port_db.worker_env(WorkerPart.YARD), WorkerPart.YARD)
        worker = Worker(
            job.DEFINITION, lambda: connect_worker(settings), self.queues, load_schemas(SCHEMAS)
        )
        worker.process_message(json.dumps(message).encode())
        return run

    def sql(self, query: str, *args: object) -> None:
        with self.root.cursor() as cursor:
            cursor.execute(query, args)
        self.root.commit()

    def fetch(self, query: str, *args: object) -> tuple[Any, ...]:
        self.root.commit()
        with self.root.cursor() as cursor:
            cursor.execute(query, args)
            return tuple(cursor.fetchall())

    def run_row(self, run: int) -> tuple[str, str | None, str | None, int, dict[str, Any]]:
        [(status, outcome, category, retries, detail)] = self.fetch(
            "SELECT status, outcome, error_category, retry_count, result_detail "
            "FROM yard_runs WHERE id = %s",
            run,
        )
        return status, outcome, category, retries, json.loads(detail) if detail else {}

    def recommendation(self, call: dict[str, Any]) -> tuple[Any, ...]:
        [row] = self.fetch(
            "SELECT lifecycle_status, confidence, failure_reason, rationale_template_id, "
            "rationale_params FROM terminal_recommendations WHERE id = %s",
            call["yard_rec"],
        )
        return tuple(row)

    def placed(self, call: dict[str, Any]) -> dict[int, int]:
        return dict(
            self.fetch(
                "SELECT manifest_entry_id, yard_slot_id FROM yard_placement_items "
                "WHERE terminal_recommendation_id = %s",
                call["yard_rec"],
            )
        )

    def completions(self) -> list[dict[str, Any]]:
        return [json.loads(item) for item in self.queues.lrange(AI_RESULTS_QUEUE, 0, -1)]


@pytest.fixture
def demo(root: Any, port_db: PortDatabase, queues: redis.Redis) -> DemoYard:
    return DemoYard(root, port_db, queues)


def assert_failed(demo: DemoYard, call: dict[str, Any], run: int, category: str, text: str) -> None:
    """GENERATION_FAILED everywhere CT-11 records it, with the reason, and nothing placed."""
    status, outcome, stored, _, detail = demo.run_row(run)
    assert (status, outcome, stored) == ("FAILED", "GENERATION_FAILED", category)
    assert detail["failure_reason"]["error_category"] == category
    lifecycle, confidence, reason, _, _ = demo.recommendation(call)
    assert (lifecycle, confidence) == ("GENERATION_FAILED", None)
    assert reason.startswith(f"{category}: ")
    assert text in reason
    assert demo.placed(call) == {}
    [message] = demo.completions()
    assert (message["outcome"], message["error_category"]) == ("GENERATION_FAILED", category)
    assert message["terminal_recommendation_id"] == call["yard_rec"]


# --- Generated ------------------------------------------------------------------------------


def test_a_call_is_placed_and_every_row_is_written(demo: DemoYard) -> None:
    call = demo.call("22G1", "45G1", "22R1")
    before = demo.fetch("SELECT id, container_id, status FROM yard_slots ORDER BY id")
    run = demo.send(call)
    status, outcome, category, retries, detail = demo.run_row(run)
    assert (status, outcome, category, retries) == ("DONE", "YARD_REC_GENERATED", None, 0)
    assert (detail["in_scope_count"], detail["placed_count"]) == (3, 3)
    assert {p["departure_at"] for p in detail["placements"]} == {"2027-01-13T00:00:00Z"}
    assert {p["departure_source"] for p in detail["placements"]} == {"IMPORT_DWELL"}
    assert set(demo.placed(call)) == set(call["entries"])
    assert demo.placed(call)[call["entries"][2]] == demo.slot(demo.reefer, 1, 1, 1)
    lifecycle, confidence, reason, template, params = demo.recommendation(call)
    assert (lifecycle, confidence, reason) == ("YARD_REC_GENERATED", Decimal("1.000"), None)
    assert template == demo.template
    assert json.loads(params) == {"vessel": call["vessel"], "etb": "2027-01-10T00:00:00Z"}
    [message] = demo.completions()
    assert message["outcome"] == "YARD_REC_GENERATED"
    assert message["terminal_recommendation_id"] == call["yard_rec"]
    # Nothing is reserved: the worker never touches yard_slots.
    assert demo.fetch("SELECT id, container_id, status FROM yard_slots ORDER BY id") == before


def test_containers_for_other_ports_are_out_of_scope(demo: DemoYard) -> None:
    call = demo.call("22G1")
    demo.entry(call["file"], "22G1", port_of_discharge="GRPIR")
    assert demo.run_row(demo.send(call))[4]["in_scope_count"] == 1


def test_a_partial_placement_is_generated_with_reason_codes(demo: DemoYard) -> None:
    call = demo.call("22R1", "22R1", "22G1")
    detail = demo.run_row(demo.send(call))[4]
    assert detail["placed_count"] == 2
    assert [u["reason_code"] for u in detail["unplaced"]] == ["NO_REEFER_CAPACITY"]
    assert demo.recommendation(call)[1] == Decimal("0.667")


def test_dangerous_goods_and_oversize_use_their_own_zones(demo: DemoYard) -> None:
    dg = demo.zone(TERMINAL, "DANGEROUS_GOODS", bays=1, rows=1)
    seed_row(demo.root, "dg_zone_allowed_classes", yard_zone_id=dg, imdg_class="3")
    oog = demo.zone(TERMINAL, "OOG", bays=1, rows=1)
    seed_row(
        demo.root,
        "oog_zone_details",
        yard_zone_id=oog,
        max_length=None,
        max_width="3.00",
        max_height=None,
        max_weight="30.00",
    )
    call = demo.call("22G1", imdg_class="3")
    wide = demo.entry(call["file"], "22G1", oog_over_right_cm=50)
    too_wide = demo.entry(call["file"], "22G1", oog_over_right_cm=60)
    wrong_class = demo.entry(call["file"], "22G1", imdg_class="8")
    detail = demo.run_row(demo.send(call))[4]
    assert demo.placed(call) == {
        call["entries"][0]: demo.slot(dg, 1, 1, 1),
        wide: demo.slot(oog, 1, 1, 1),
    }
    assert {u["manifest_entry_id"]: u["reason_code"] for u in detail["unplaced"]} == {
        too_wide: "NO_OOG_ZONE",
        wrong_class: "NO_DG_ZONE",
    }


def test_the_greedy_fallback_is_written_and_logged(
    demo: DemoYard, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.setattr(solver, "_cp_sat", lambda *_: None)  # nothing found in time
    caplog.set_level(logging.INFO, logger="common.runtime")
    call = demo.call("22G1")
    run = demo.send(call)
    assert demo.run_row(run)[0] == "DONE"
    assert len(demo.placed(call)) == 1
    (record,) = [r for r in caplog.records if r.getMessage() == "yard_solved"]
    assert record.levelno == logging.WARNING
    assert record.__dict__["fields"]["fallback_used"] is True


def test_without_a_dwell_time_departures_are_unknown(demo: DemoYard) -> None:
    demo.sql("DELETE FROM port_settings WHERE setting_key = 'yard_import_dwell_hours'")
    call = demo.call("22G1")
    [placement] = demo.run_row(demo.send(call))[4]["placements"]
    assert (placement["departure_at"], placement["departure_source"]) == (None, "UNKNOWN")


# --- What is already taken ------------------------------------------------------------------


def _fill_all_but(demo: DemoYard, *free: int) -> None:
    marks = ", ".join(["%s"] * len(free))
    demo.sql(f"UPDATE yard_slots SET status = 'BLOCKED' WHERE id NOT IN ({marks})", *free)  # noqa: S608


def test_a_held_slot_is_taken_and_a_later_box_above_it_is_a_rehandle(demo: DemoYard) -> None:
    low, high = (demo.slot(demo.general, 1, 1, tier) for tier in (1, 2))
    _fill_all_but(demo, low, high)
    early = demo.call("22G1", start=T0 - timedelta(days=2))
    demo.hold(early["yard_rec"], early["entries"][0], low)
    call = demo.call("22G1")
    detail = demo.run_row(demo.send(call))[4]
    assert demo.placed(call) == {call["entries"][0]: high}
    assert detail["placements"][0]["expected_rehandles"] == 1
    assert demo.recommendation(call)[1] == Decimal("0.000")


@pytest.mark.parametrize("plan_status", ["CANCELLED", "COMPLETED"])
def test_a_hold_ends_with_its_plan(demo: DemoYard, plan_status: str) -> None:
    low = demo.slot(demo.general, 1, 1, 1)
    _fill_all_but(demo, low)
    early = demo.call("22G1")
    demo.hold(early["yard_rec"], early["entries"][0], low)
    demo.sql("UPDATE operational_plans SET status = %s WHERE id = %s", plan_status, early["plan"])
    call = demo.call("22G1")
    demo.send(call)
    assert demo.placed(call) == {call["entries"][0]: low}


def test_a_hold_ends_when_the_box_is_recorded_in_any_slot(demo: DemoYard) -> None:
    """Ruling Y4: the CT Supervisor put it somewhere else."""
    held, actual = (demo.slot(demo.general, bay, 1, 1) for bay in (1, 2))
    _fill_all_but(demo, held, actual)
    early = demo.call("22G1")
    demo.hold(early["yard_rec"], early["entries"][0], held)
    demo.record(actual, demo.container_of(early["entries"][0]))
    call = demo.call("22G1")
    demo.send(call)
    assert demo.placed(call) == {call["entries"][0]: held}


def test_a_replanned_call_still_holds_its_accepted_slot(demo: DemoYard) -> None:
    """Ruling Y9: the plan row now points at the newer recommendation."""
    low, high = (demo.slot(demo.general, 1, 1, tier) for tier in (1, 2))
    _fill_all_but(demo, low, high)
    early = demo.call("22G1", start=T0 - timedelta(days=2))
    demo.hold(early["yard_rec"], early["entries"][0], low)
    demo.sql("UPDATE operational_plans SET recommendation_id = 99999 WHERE id = %s", early["plan"])
    call = demo.call("22G1")
    detail = demo.run_row(demo.send(call))[4]
    assert demo.placed(call) == {call["entries"][0]: high}
    assert detail["placements"][0]["expected_rehandles"] == 1  # timed by the call's current plan


@pytest.mark.parametrize("plan_status", ["CANCELLED", "COMPLETED"])
def test_a_replanned_calls_older_hold_ends_with_its_current_plan(
    demo: DemoYard, plan_status: str
) -> None:
    """The older recommendation has no plan row of its own that could show the end."""
    low = demo.slot(demo.general, 1, 1, 1)
    _fill_all_but(demo, low)
    early = demo.call("22G1", start=T0 - timedelta(days=2))
    demo.hold(early["yard_rec"], early["entries"][0], low)
    demo.sql(
        "UPDATE operational_plans SET recommendation_id = 99999, status = %s WHERE id = %s",
        plan_status,
        early["plan"],
    )
    call = demo.call("22G1")
    demo.send(call)
    assert demo.placed(call) == {call["entries"][0]: low}


def test_a_call_is_not_blocked_by_its_own_older_recommendation(demo: DemoYard) -> None:
    """Ruling Y9: the same containers are being placed again."""
    low = demo.slot(demo.general, 1, 1, 1)
    _fill_all_but(demo, low)
    call = demo.call("22G1")
    older = demo.yard_recommendation(88888, "YARD_REC_ACCEPTED")
    demo.hold(older, call["entries"][0], low)
    demo.send(call)
    assert demo.placed(call) == {call["entries"][0]: low}


def test_a_recorded_box_takes_the_departure_of_its_own_call(demo: DemoYard) -> None:
    low, high = (demo.slot(demo.general, 1, 1, tier) for tier in (1, 2))
    _fill_all_but(demo, low, high)
    late = demo.call("22G1", start=T0 + timedelta(days=5))
    demo.record(low, demo.container_of(late["entries"][0]))
    call = demo.call("22G1")
    detail = demo.run_row(demo.send(call))[4]
    assert demo.placed(call) == {call["entries"][0]: high}
    assert detail["placements"][0]["expected_rehandles"] == 0


def test_a_recorded_forty_foot_box_takes_both_bays(demo: DemoYard) -> None:
    slots = [demo.slot(demo.general, bay, 1, tier) for bay in (1, 2) for tier in (1, 2)]
    _fill_all_but(demo, *slots)
    early = demo.call("45G1")
    demo.record(slots[0], demo.container_of(early["entries"][0]))
    call = demo.call("22G1", "45G1")
    detail = demo.run_row(demo.send(call))[4]
    assert demo.placed(call) == {call["entries"][1]: slots[1]}
    # Row 2 could hold 20 ft but is blocked, so it's a lack of room, not of a slot length.
    assert [u["reason_code"] for u in detail["unplaced"]] == ["NO_CAPACITY"]


# --- Space kept for expected calls (hard limit) ----------------------------------------------


@pytest.mark.parametrize(
    ("status", "terminal", "placed"),
    [
        ("SUBMITTED", TERMINAL, 1),
        ("RECOMMENDATION_GENERATED", TERMINAL, 1),
        ("PLAN_CANCELLED", TERMINAL, 2),
        ("REJECTED", TERMINAL, 2),
        ("SUBMITTED", OTHER_TERMINAL, 2),
    ],
)
def test_space_is_kept_for_calls_that_have_no_plan_yet(
    demo: DemoYard, status: str, terminal: int, placed: int
) -> None:
    _fill_all_but(demo, *(demo.slot(demo.general, 1, 1, tier) for tier in (1, 2)))
    demo.call("22G1", planned=False, status=status, terminal=terminal)
    call = demo.call("22G1", "22G1")
    detail = demo.run_row(demo.send(call))[4]
    assert detail["placed_count"] == placed
    assert [u["reason_code"] for u in detail["unplaced"]] == ["NO_CAPACITY"] * (2 - placed)


# --- Failures write failure_reason ------------------------------------------------------------


def test_nothing_placed_is_infeasible_with_the_reasons(demo: DemoYard) -> None:
    call = demo.call("22G1", imdg_class="3")
    run = demo.send(call)
    assert_failed(demo, call, run, "INFEASIBLE", "NO_DG_ZONE 1")
    assert demo.run_row(run)[3] == 0  # not retried


@pytest.mark.parametrize(
    ("break_it", "text"),
    [
        ("UPDATE operational_plans SET status = 'CANCELLED'", "confirmed plan"),
        ("UPDATE operational_plans SET recommendation_id = 99999", "confirmed plan"),
        ("UPDATE baplie_files SET status = 'REPLACED'", "BAPLIE"),
        ("UPDATE baplie_files SET parse_status = 'QUARANTINED'", "BAPLIE"),
        ("UPDATE container_manifest_entries SET full_empty = NULL", "manifest lines"),
        ("UPDATE container_manifest_entries SET port_of_discharge = NULL", "manifest lines"),
        ("UPDATE container_manifest_entries SET port_of_discharge = 'GRPIR'", "no container"),
    ],
)
def test_each_precondition_fails_the_run(demo: DemoYard, break_it: str, text: str) -> None:
    call = demo.call("22G1")
    demo.sql(break_it)
    assert_failed(demo, call, demo.send(call), "PRECONDITION_FAILED", text)


@pytest.mark.parametrize(
    ("break_it", "text"),
    [
        ("UPDATE yard_slots SET status = 'BLOCKED'", "active slots"),
        ("UPDATE storage_facilities SET status = 'MAINTENANCE'", "active slots"),
        ("UPDATE port_profiles SET port_code = NULL", "port_code"),
        # The production blockers: no value or text is assumed.
        (
            "DELETE FROM port_settings WHERE setting_key = 'yard_solver_time_limit_seconds'",
            "yard_solver_time_limit_seconds",
        ),
        ("DELETE FROM rationale_templates", "YARD_PLACEMENT"),
        ("UPDATE rationale_templates SET template_text = '{value} of {limit}'", "needs"),
    ],
)
def test_missing_configuration_fails_the_run(demo: DemoYard, break_it: str, text: str) -> None:
    call = demo.call("22G1")
    demo.sql(break_it)
    assert_failed(demo, call, demo.send(call), "CONFIGURATION_ERROR", text)


def test_a_terminal_that_is_not_for_containers_fails(demo: DemoYard) -> None:
    call = demo.call("22G1")
    # chk_tr_type_terminal forbids this row, so the check is off for this one statement.
    demo.sql("ALTER TABLE terminal_recommendations ALTER CHECK chk_tr_type_terminal NOT ENFORCED")
    try:
        demo.sql("UPDATE terminal_recommendations SET terminal_type = 'NON_CONTAINER'")
        assert_failed(demo, call, demo.send(call), "PRECONDITION_FAILED", "container terminal")
    finally:
        demo.sql("DELETE FROM terminal_recommendations")
        demo.sql("ALTER TABLE terminal_recommendations ALTER CHECK chk_tr_type_terminal ENFORCED")


# --- All or nothing ---------------------------------------------------------------------------


def test_a_failure_mid_write_leaves_nothing_and_is_retried_once(
    demo: DemoYard, monkeypatch: pytest.MonkeyPatch
) -> None:
    def failing(*_: object) -> bool:
        raise RuntimeError("injected after the items were inserted")

    monkeypatch.setattr(WorkerRepository, "update_terminal_recommendation", failing)
    call = demo.call("22G1")
    run = demo.send(call)
    assert_failed(demo, call, run, "INTERNAL_ERROR", "RuntimeError")
    assert demo.run_row(run)[3] == 1


def test_a_run_replaced_during_the_solve_writes_and_sends_nothing(
    demo: DemoYard, monkeypatch: pytest.MonkeyPatch
) -> None:
    call = demo.call("22G1")
    real = solve

    def replaced_meanwhile(*args: Any, **kwargs: Any) -> Any:
        demo.sql("UPDATE yard_runs SET status = 'REPLACED'")
        return real(*args, **kwargs)

    monkeypatch.setattr(job, "solve", replaced_meanwhile)
    run = demo.send(call)
    assert demo.run_row(run)[0] == "REPLACED"
    assert demo.recommendation(call)[0] == "YARD_REC_REQUESTED"
    assert demo.placed(call) == {}
    assert demo.completions() == []


def test_a_plan_that_breaks_a_rule_is_never_written(
    demo: DemoYard, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(job, "violations", lambda *_, **__: ["injected"])
    call = demo.call("22G1")
    assert_failed(demo, call, demo.send(call), "INTERNAL_ERROR", "YardSolverError")


def test_a_message_delivered_twice_is_handled_once(demo: DemoYard) -> None:
    call = demo.call("22G1")
    run = demo.send(call)
    demo.send(call, run)
    assert len(demo.placed(call)) == 1
    assert len(demo.completions()) == 1
