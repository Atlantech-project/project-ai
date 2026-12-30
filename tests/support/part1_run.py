"""A SYNTHETIC port for the Part 1 run tests (AI-048), driven through the real runtime.

The vessel, channel, berth and every limit are made up; none is a real or proposed operating value.
The forecast is the AI-020 recording of 2026-12-07 and the tide set is the committed EOT20 one.
"""

import csv
import json
import uuid
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, Final

import pymysql
import redis

from common.config import WorkerPart, load_env_settings
from common.db.connection import connect_worker
from common.registry import ArtifactStore
from common.runtime.envelope import JobType, load_schemas
from common.runtime.worker import AI_RESULTS_QUEUE, Worker, WorkerDefinition
from part1.ingestion.providers import OpenMeteoProvider, Provider, StormglassProvider
from part1.providers.result import Location
from part1.run import job
from tests.support.part1_env import (
    recorded_open_meteo,
    seed_active_set,
    seed_port,
    seed_setting,
    unreachable,
)
from tests.support.port_db import PortDatabase, seed_row

ROOT: Final = Path(__file__).resolve().parents[2]
SCHEMAS: Final = ROOT / "docs" / "ref" / "ai-payloads"
TIDE_CSV: Final = ROOT / "data" / "tide" / "EOT20_DAMIETTA_V1.csv"
NOW: Final = datetime(2026, 12, 7, 13, 10, tzinfo=UTC)
TERMINAL: Final = 7
VESSEL_TYPE: Final = 21
TABLES: Final = (
    "blocked_periods",
    "feasible_windows",
    "entry_window_proposals",
    "demand_forecast_slots",
    "part1_runs",
    "environment_forecast_points",
    "forecast_runs",
    "tide_prediction_points",
    "tide_prediction_runs",
    "tide_constituents",
    "tide_constituent_sets",
    "container_manifest_entries",
    "baplie_files",
    "berthing_requests",
    "vessels",
    "berth_terminals",
    "berths",
    "navigation_channels",
    "safety_constraints",
    "constraint_types",
    "port_settings",
    "port_profiles",
)
INT_SETTINGS: Final = {
    "part1_assessment_horizon_hours": "72",
    "part1_time_step_minutes": "30",
    "part1_min_window_minutes": "60",
    "demand_slot_minutes": "60",
    "part1_stored_data_max_age_hours": "48",
    "part1_max_interpolation_gap_minutes": "60",
    "part1_max_retries": "3",
}
DECIMAL_SETTINGS: Final = {
    "ukc_squat_min_depth_draft_ratio": "1.1",
    "ukc_squat_open_water_depth_draft_ratio": "1.4",
    "ukc_squat_open_water_blockage": "0.10",
    "ukc_squat_max_blockage": "0.25",
    "ukc_squat_cb_min": "0.5",
    "ukc_squat_cb_max": "0.85",
}


def clear(root: pymysql.connections.Connection[Any]) -> None:
    with root.cursor() as cursor:
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        for table in TABLES:
            cursor.execute(f"DELETE FROM `{table}`")  # noqa: S608 - fixed names
    root.commit()


@dataclass
class Part1Port:
    root: pymysql.connections.Connection[Any]
    port_db: PortDatabase
    queues: redis.Redis
    artifacts: Path
    # Called when a provider is asked, so a test can act as the Backend during a run.
    during_pull: Callable[[], None] = lambda: None
    providers_up: bool = True
    types: dict[str, int] = field(default_factory=dict)
    channel: int = 0
    berth: int = 0

    def __post_init__(self) -> None:
        seed_port(self.root)
        self._onboard_tide()
        for key, value in INT_SETTINGS.items():
            seed_setting(self.root, key, value)
        for key, value in DECIMAL_SETTINGS.items():
            seed_setting(self.root, key, value, "DECIMAL")
        for code, category, unit, comparator in (
            ("MAX_WIND_KN", "ENVIRONMENTAL", "KNOTS", "MAX_ALLOWED"),
            ("MAX_WAVE_HEIGHT_M", "ENVIRONMENTAL", "METRES", "MAX_ALLOWED"),
            ("MIN_UKC_M", "UKC", "METRES", "MIN_REQUIRED"),
        ):
            self.types[code] = seed_row(
                self.root,
                "constraint_types",
                code=code,
                category=category,
                unit=unit,
                comparator=comparator,
            )
        self.limit("MAX_WIND_KN", "25")
        self.limit("MIN_UKC_M", "1")
        self.channel = self.add_channel("SYNTHETIC CHANNEL", "16")
        self.berth = seed_row(
            self.root,
            "berths",
            code="SYN-B1",
            length=300,
            max_vessel_loa=280,
            water_depth="15",
            depth_datum="LAT",
            status="ACTIVE",
        )
        seed_row(self.root, "berth_terminals", berth_id=self.berth, terminal_id=TERMINAL)

    def _onboard_tide(self) -> None:
        set_id = seed_active_set(self.root)
        columns = ("constituent_code", "amplitude", "phase_lag", "speed_deg_per_hour")
        with TIDE_CSV.open(encoding="utf-8", newline="") as handle:
            rows = [(set_id, *(row[c] for c in columns)) for row in csv.DictReader(handle)]
        with self.root.cursor() as cursor:
            cursor.executemany(
                "INSERT INTO tide_constituents (constituent_set_id, constituent_code, amplitude, "
                "phase_lag, speed_deg_per_hour) VALUES (%s, %s, %s, %s, %s)",
                rows,
            )
        self.root.commit()

    # --- The Backend's side ---------------------------------------------------------------

    def limit(self, code: str, value: str, **scope: object) -> int:
        return seed_row(
            self.root,
            "safety_constraints",
            constraint_type_id=self.types[code],
            value=value,
            active_from="2026-01-01 00:00:00",
            **scope,
        )

    def add_channel(self, name: str, depth: str) -> int:
        return seed_row(
            self.root,
            "navigation_channels",
            name=name,
            depth=depth,
            depth_datum="LAT",
            width="250",
            speed_limit_knots="8",
            is_active=1,
        )

    def request(self, status: str = "CUSTOMS_APPROVED") -> int:
        [(count,)] = self.fetch("SELECT COUNT(*) FROM vessels")
        vessel = seed_row(
            self.root,
            "vessels",
            imo_number=f"{9000000 + count}",
            loa=200,
            beam=32,
            max_draft=12,
            vessel_type_id=VESSEL_TYPE,
        )
        return seed_row(
            self.root,
            "berthing_requests",
            vessel_id=vessel,
            requested_terminal_id=TERMINAL,
            requested_eta="2026-12-08 06:00:00",
            status=status,
            arrival_draft=10,
            block_coefficient="0.7",
            gross_tonnage=30000,
            deadweight_tonnes=40000,
            source="MANUAL",
            submitted_by=1,
        )

    def queue_run(self, request: int) -> int:
        return seed_row(self.root, "part1_runs", berthing_request_id=request, status="QUEUED")

    def sql(self, query: str, *args: object) -> None:
        with self.root.cursor() as cursor:
            cursor.execute(query, args)
        self.root.commit()

    # --- The run ----------------------------------------------------------------------------

    def providers(self, position: Location, z0: Decimal | None) -> Sequence[Provider]:
        recorded = recorded_open_meteo()

        def get(url: str, headers: Any) -> bytes:
            self.during_pull()
            return (recorded if self.providers_up else unreachable)(url, headers)

        return [
            OpenMeteoProvider(position, z0, get=get),
            StormglassProvider(position, "k", z0, get=unreachable),
        ]

    def send(self, request: int, run: int | None = None, **payload: object) -> int:
        """Handle one PART1_RUN message as the deployed worker would; returns the run id."""
        run = self.queue_run(request) if run is None else run
        message = {
            "contract_version": "1.0",
            "job_type": "PART1_RUN",
            "job_id": str(uuid.uuid4()),
            "run_id": run,
            "enqueued_at": "2026-12-07T13:09:58Z",
            "triggered_by_user_id": None,
            "payload": {"berthing_request_id": request, "reason": "CUSTOMS_APPROVAL"} | payload,
        }
        settings = load_env_settings(self.port_db.worker_env(WorkerPart.PART1), WorkerPart.PART1)
        definition = WorkerDefinition(
            JobType.PART1_RUN,
            job.make_handler(self.providers, ArtifactStore(self.artifacts), lambda: NOW),
            job.USED_SETTING_KEYS,
            job.WORKER_VERSION,
        )
        worker = Worker(
            definition, lambda: connect_worker(settings), self.queues, load_schemas(SCHEMAS)
        )
        worker.process_message(json.dumps(message).encode())
        return run

    # --- What it left ------------------------------------------------------------------------

    def fetch(self, query: str, *args: object) -> tuple[Any, ...]:
        self.root.commit()
        with self.root.cursor() as cursor:
            cursor.execute(query, args)
            return tuple(cursor.fetchall())

    def run_row(self, run: int) -> tuple[Any, ...]:
        """(status, outcome, retry_count, entry_window_proposal_id)"""
        [row] = self.fetch(
            "SELECT status, outcome, retry_count, entry_window_proposal_id FROM part1_runs "
            "WHERE id = %s",
            run,
        )
        return tuple(row)

    def windows(self, proposal: int) -> list[tuple[datetime, datetime]]:
        rows = self.fetch(
            "SELECT window_start, window_end FROM feasible_windows WHERE proposal_id = %s "
            "ORDER BY window_start",
            proposal,
        )
        return [(a.replace(tzinfo=UTC), b.replace(tzinfo=UTC)) for a, b in rows]

    def blocked(self, proposal: int) -> list[tuple[datetime, datetime, str]]:
        rows = self.fetch(
            "SELECT b.period_start, b.period_end, t.code FROM blocked_periods b "
            "JOIN constraint_types t ON t.id = b.limiting_constraint_type_id "
            "WHERE b.proposal_id = %s ORDER BY b.period_start, t.code",
            proposal,
        )
        return [(a.replace(tzinfo=UTC), b.replace(tzinfo=UTC), code) for a, b, code in rows]

    def counts(self) -> dict[str, int]:
        """Rows in every table a run writes besides its own run row."""
        tables = (
            "entry_window_proposals",
            "feasible_windows",
            "blocked_periods",
            "demand_forecast_slots",
            "forecast_runs",
            "tide_prediction_runs",
        )
        return {
            t: int(self.fetch(f"SELECT COUNT(*) FROM `{t}`")[0][0])  # noqa: S608 - fixed names
            for t in tables
        }

    def completions(self) -> list[dict[str, Any]]:
        return [json.loads(item) for item in self.queues.lrange(AI_RESULTS_QUEUE, 0, -1)]
