"""Seed rows and recorded provider answers for the Part 1 A1–A3 integration tests (AI-040 on)."""

import itertools
import urllib.error
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any, Final

import pymysql

from tests.support.port_db import seed_row

FIXTURES: Final = Path(__file__).resolve().parents[1] / "fixtures" / "providers"
OPEN_METEO_DAY: Final = "2026-12-07"
STORMGLASS_DAY: Final = "2026-12-07"

# Tables the A1–A3 tests write, children before parents.
PART1_ENV_TABLES: Final = (
    "environment_forecast_points",
    "forecast_runs",
    "tide_prediction_points",
    "tide_prediction_runs",
    "tide_constituents",
    "tide_constituent_sets",
    "berthing_requests",
    "port_settings",
    "port_profiles",
)

HttpGet = Callable[[str, Mapping[str, str]], bytes]
_VESSELS: Final = itertools.count(1)  # one vessel per seeded request (SYNTHETIC ids)


def clear(root: pymysql.connections.Connection[Any]) -> None:
    with root.cursor() as cursor:
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        for table in PART1_ENV_TABLES:
            cursor.execute(f"DELETE FROM `{table}`")  # noqa: S608
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
    root.commit()


def seed_port(root: pymysql.connections.Connection[Any]) -> None:
    """The single port profile, at the Damietta position (DEC-21)."""
    seed_row(root, "port_profiles", id=1, latitude="31.460000", longitude="31.760000")


def seed_setting(
    root: pymysql.connections.Connection[Any], key: str, value: str, value_type: str = "INT"
) -> None:
    """A `port_settings` row; values are the test's own, not seed values."""
    with root.cursor() as cursor:
        cursor.execute(
            "INSERT INTO port_settings (setting_key, setting_value, value_type) "
            "VALUES (%s, %s, %s) ON DUPLICATE KEY UPDATE setting_value = VALUES(setting_value)",
            (key, value, value_type),
        )
    root.commit()


def seed_active_set(
    root: pymysql.connections.Connection[Any],
    label: str = "EOT20_DAMIETTA_V1",
    datum: str = "LAT",
) -> int:
    return seed_row(
        root,
        "tide_constituent_sets",
        version_label=label,
        datum_reference=datum,
        valid_from="2026-01-01",
        is_active=1,
    )


def seed_request(root: pymysql.connections.Connection[Any]) -> int:
    """A berthing request as the Backend creates it (its own foreign keys are not checked)."""
    with root.cursor() as cursor:
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
    try:
        return seed_row(
            root,
            "berthing_requests",
            vessel_id=next(_VESSELS),
            arrival_draft=10,
            block_coefficient=0.7,
            gross_tonnage=30000,
            deadweight_tonnes=40000,
            source="MANUAL",
            submitted_by=1,
        )
    finally:
        with root.cursor() as cursor:
            cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        root.commit()


def recorded_open_meteo(asked: list[str] | None = None) -> HttpGet:
    """Answers the Forecast and Marine APIs with the answers recorded by AI-020."""

    def get(url: str, headers: Mapping[str, str]) -> bytes:
        if asked is not None:
            asked.append(url)
        kind = "marine" if url.startswith("https://marine-api.") else "forecast"
        return (FIXTURES / f"openmeteo_{kind}_damietta_{OPEN_METEO_DAY}.json").read_bytes()

    return get


def recorded_stormglass(asked: list[str] | None = None) -> HttpGet:
    """Answers the weather point API with the Stormglass answers recorded by AI-020."""

    def get(url: str, headers: Mapping[str, str]) -> bytes:
        if asked is not None:
            asked.append(url)
        kind = "marine" if "waveHeight" in url else "weather"
        return (FIXTURES / f"stormglass_{kind}_damietta_{STORMGLASS_DAY}.json").read_bytes()

    return get


def unreachable(url: str, headers: Mapping[str, str]) -> bytes:
    raise urllib.error.URLError("provider unreachable (test)")


def seed_forecast_run(
    root: pymysql.connections.Connection[Any],
    *,
    pulled_at: str,
    horizon_start: str | None,
    horizon_end: str | None,
    pull_type: str = "SCHEDULED",
    status: str = "SUCCESS",
    berthing_request_id: int | None = None,
) -> int:
    """A stored run as an earlier pull left it (times are UTC 'YYYY-MM-DD HH:MM:SS')."""
    return seed_row(
        root,
        "forecast_runs",
        source="OPEN_METEO",
        pull_type=pull_type,
        provider_rank="PRIMARY" if status == "SUCCESS" else None,
        data_stale=0,
        berthing_request_id=berthing_request_id,
        status=status,
        pulled_at=pulled_at,
        horizon_start=horizon_start,
        horizon_end=horizon_end,
        wind_speed_unit="KM_PER_HOUR",
        current_speed_unit="KM_PER_HOUR",
        visibility_unit="METRES",
    )
