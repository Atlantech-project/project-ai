"""A2 astronomical tide (AI-042): hourly heights on the set's datum, and the CI check.

The self-consistency check replaces backlog criterion 3 ("Validation from AI-021 re-run in CI on
a fixed period"): the ADMIRALTY reference was cancelled on 2026-12-07. So the stored Damietta set,
read the way A2 reads `tide_constituents` rows, must reproduce pyTMD's prediction from the
unrounded EOT20 constants at the same cell within the schema-rounding bound, over a fixed 30-day
period.
"""

import csv
import json
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Final

import numpy as np
import pytest

from common.config import ConfigurationError
from part1.tide.compute import (
    TideRun,
    constituents_from_rows,
    heights_on_datum,
    hourly_times,
    tide_due,
)
from tools.tide.constituents import (
    as_datetime64,
    check_self_consistency,
    predict,
    predict_harmonics,
    rounding_bound,
)

ROOT: Final = Path(__file__).resolve().parents[4]
SET_CSV: Final = ROOT / "data" / "tide" / "EOT20_DAMIETTA_V1.csv"
MODEL_CELL: Final = ROOT / "tests" / "fixtures" / "tide" / "EOT20_DAMIETTA_V1_model_cell.json"
Z0: Final = Decimal("0.243")
FIXED_START: Final = datetime(2026, 1, 1, tzinfo=UTC)  # the AI-021 check period
FIXED_DAYS: Final = 30
HEIGHT_ROUNDING_M: Final = 0.0005  # half a unit of tide_prediction_points.height decimal(5,3)
NOW: Final = datetime(2026, 12, 7, 13, 10, tzinfo=UTC)


def stored_rows() -> list[dict[str, object]]:
    """The set as the database returns it: DECIMAL columns as `Decimal`."""
    with SET_CSV.open(encoding="utf-8", newline="") as handle:
        return [
            {
                "constituent_code": row["constituent_code"],
                "amplitude": Decimal(row["amplitude"]),
                "phase_lag": Decimal(row["phase_lag"]),
                "speed_deg_per_hour": Decimal(row["speed_deg_per_hour"]),
            }
            for row in csv.DictReader(handle)
        ]


def model_hc() -> dict[str, complex]:
    record = json.loads(MODEL_CELL.read_text(encoding="utf-8"))
    return {name: complex(re, im) for name, (re, im) in record["harmonic_constants"].items()}


def test_hourly_times_span_the_window_on_whole_hours() -> None:
    times = hourly_times(NOW, NOW + timedelta(hours=3))
    assert times[0] == datetime(2026, 12, 7, 13, tzinfo=UTC)
    assert times[-1] == datetime(2026, 12, 7, 17, tzinfo=UTC)
    assert len(times) == 5


def test_rows_become_constituents_with_the_table_checks() -> None:
    constituents = constituents_from_rows(stored_rows())
    assert len(constituents) == 17
    with pytest.raises(ConfigurationError, match="M2"):
        constituents_from_rows(
            [
                {
                    "constituent_code": "M2",
                    "amplitude": Decimal("0.1"),
                    "phase_lag": Decimal("360"),
                    "speed_deg_per_hour": Decimal("28.984104"),
                }
            ]
        )


def test_an_empty_set_is_a_configuration_error() -> None:
    with pytest.raises(ConfigurationError, match="no constituents"):
        constituents_from_rows([])


def test_heights_are_the_prediction_plus_z0_rounded_to_the_millimetre() -> None:
    constituents = constituents_from_rows(stored_rows())
    times = hourly_times(NOW, NOW + timedelta(hours=24))
    heights = heights_on_datum(constituents, Z0, times)
    expected = predict(constituents, as_datetime64(times)) + float(Z0)
    assert all(h == h.quantize(Decimal("0.001")) for h in heights)
    assert np.max(np.abs(np.array([float(h) for h in heights]) - expected)) <= HEIGHT_ROUNDING_M
    assert all(h >= Decimal("-0.001") for h in heights)  # on LAT: never (meaningfully) below 0


def test_the_stored_set_reproduces_the_model_on_the_fixed_period() -> None:
    """The AI-021 self-consistency check, on the rows as A2 reads them (CI, criterion 3)."""
    check = check_self_consistency(
        constituents_from_rows(stored_rows()), model_hc(), FIXED_START, days=FIXED_DAYS
    )
    assert check.passed, check
    assert check.max_abs_m <= check.max_bound_m


def test_a2_hourly_heights_match_the_model_within_the_rounding_bounds() -> None:
    """A2's stored heights = model prediction + Z0, within the set's and the height's rounding."""
    constituents = constituents_from_rows(stored_rows())
    times = hourly_times(FIXED_START, FIXED_START + timedelta(days=FIXED_DAYS))
    grid = as_datetime64(times)
    heights = np.array([float(h) for h in heights_on_datum(constituents, Z0, times)])
    model = predict_harmonics(model_hc(), grid) + float(Z0)
    bound = rounding_bound(constituents, grid) + HEIGHT_ROUNDING_M
    assert np.all(np.abs(heights - model) <= bound + 1e-12)


def test_a_wrong_constant_fails_the_check() -> None:
    rows = stored_rows()
    m2 = next(r for r in rows if r["constituent_code"] == "M2")
    m2["phase_lag"] = Decimal(str(m2["phase_lag"])) + Decimal("0.5")
    check = check_self_consistency(
        constituents_from_rows(rows), model_hc(), FIXED_START, days=FIXED_DAYS
    )
    assert not check.passed


def run(computed_at: datetime, hours: int = 120) -> TideRun:
    start = computed_at.replace(minute=0, second=0, microsecond=0)
    return TideRun(1, 1, computed_at, start, start + timedelta(hours=hours))


def test_the_first_tide_run_is_due_at_once() -> None:
    assert tide_due(None, NOW)


@pytest.mark.parametrize(
    ("age", "due"),
    [(timedelta(hours=23, minutes=59), False), (timedelta(hours=24), True)],
)
def test_the_tide_run_is_daily(age: timedelta, due: bool) -> None:
    assert tide_due(run(NOW - age), NOW) is due


def test_a_run_covers_whole_hours_inside_its_horizon() -> None:
    latest = run(NOW)
    assert latest.covers(NOW, NOW + timedelta(hours=72))
    assert not latest.covers(NOW, NOW + timedelta(hours=121))
    assert not latest.covers(NOW - timedelta(hours=1), NOW)
