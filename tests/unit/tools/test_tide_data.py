"""The committed Damietta constituent set and its provenance (AI-021)."""

import json
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, Final

import pytest

from tools.tide.constituents import EOT20_CODES, lowest_astronomical_tide, read_constituents

DATA: Final = Path(__file__).resolve().parents[3] / "data" / "tide"
LABEL: Final = "EOT20_DAMIETTA_V1"


def _provenance() -> dict[str, Any]:
    return dict(json.loads((DATA / f"{LABEL}.json").read_text(encoding="utf-8")))


def test_the_set_holds_the_17_eot20_constituents_within_the_table_checks() -> None:
    rows = read_constituents(DATA / f"{LABEL}.csv")  # Constituent enforces chk_tc_values
    assert sorted(c.code for c in rows) == sorted(EOT20_CODES.values())
    assert all(c.amplitude_m == c.amplitude_m.quantize(Decimal("0.0001")) for c in rows)


def test_the_provenance_records_source_datum_epoch_cell_and_label() -> None:
    record = _provenance()
    assert record["version_label"] == LABEL and len(LABEL) <= 40
    assert record["datum_reference"] == "LAT"
    assert record["doi"] == "https://doi.org/10.17882/79489"
    assert record["licence"].startswith("CC BY 4.0")
    assert record["model_cell"] == {"latitude": 31.5, "longitude": 31.75, "distance_km": 4.55}
    assert record["lat_epoch"]["start"] == "2026-01-01T00:00:00+00:00"


def test_z0_is_the_lat_of_the_committed_set() -> None:
    record = _provenance()
    rows = read_constituents(DATA / f"{LABEL}.csv")
    start = datetime.fromisoformat(record["lat_epoch"]["start"])
    hourly = lowest_astronomical_tide(rows, start, step_minutes=60)
    assert float(hourly.z0_m) == pytest.approx(float(record["z0_m"]), abs=0.005)


def test_the_set_reproduces_the_model_within_the_rounding_bound() -> None:
    check = _provenance()["self_consistency"]
    assert check["passed"] is True
    assert check["days"] >= 30
    assert check["max_abs_m"] <= check["max_rounding_bound_m"]


def test_the_provenance_has_no_external_reference_or_validation_entry() -> None:
    # No external reference table (instruction of 2026-12-07): self-consistency is the only check.
    keys = {key.lower() for key in _provenance()}
    assert not any("reference_table" in key or "validation" in key for key in keys)
