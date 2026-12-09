"""The AI-020 payload recorder, offline."""

import json
from collections.abc import Mapping
from datetime import UTC, datetime
from pathlib import Path

from part1.providers import open_meteo
from tools.providers.record_payloads import PORT, WAVE_POINT, record, strip_key

KEY = "test-key-not-real"
NOW = datetime(2026, 12, 6, 20, 57, 44, tzinfo=UTC)


def test_strip_key_replaces_every_copy() -> None:
    assert strip_key(b'{"k": "test-key-not-real", "x": "test-key-not-real"}', KEY) == (
        b'{"k": "<redacted>", "x": "<redacted>"}'
    )
    assert strip_key(b"abc", None) == b"abc"


def test_without_a_key_only_open_meteo_is_recorded(tmp_path: Path) -> None:
    calls: list[str] = []

    def get(url: str, headers: Mapping[str, str]) -> bytes:
        calls.append(url)
        return b"{}"

    written = record(tmp_path, "L", {}, get=get, now=lambda: NOW)
    assert calls == list(open_meteo.request_urls(PORT, WAVE_POINT, 7))
    assert [p.name for p in written] == [
        "openmeteo_forecast_damietta_L.json",
        "openmeteo_marine_damietta_L.json",
        "RECORDED_L.json",
    ]


def test_with_a_key_stormglass_is_recorded_without_the_key(tmp_path: Path) -> None:
    def get(url: str, headers: Mapping[str, str]) -> bytes:
        echo = headers.get("Authorization", "")
        return json.dumps({"meta": {"echo": echo}}).encode()

    written = record(tmp_path, "L", {"STORMGLASS_API_KEY": KEY}, get=get, now=lambda: NOW)
    names = [p.name for p in written]
    assert "stormglass_weather_damietta_L.json" in names
    assert "stormglass_marine_damietta_L.json" in names
    for path in written:
        assert KEY not in path.read_text(encoding="utf-8")
    manifest = json.loads((tmp_path / "RECORDED_L.json").read_text(encoding="utf-8"))
    assert all(KEY not in entry["url"] for entry in manifest)
    assert manifest[0]["retrieved_at"] == "2026-12-06T20:57:44+00:00"
