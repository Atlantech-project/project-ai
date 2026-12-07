"""Tide validation against a reference table (AI-021), on a SYNTHETIC check.

No ADMIRALTY reference for Damietta was available on 2026-12-06, so these tests build the
reference from known constituents. They test the script, not the EOT20 constants.
"""

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path

import numpy as np
import pytest

from tools.tide.constituents import as_datetime64, make_constituent, predict
from tools.tide.extract_eot20 import nearest_ocean_cell
from tools.tide.validate import (
    Event,
    Reference,
    Tolerance,
    compare,
    extremes,
    read_reference,
    run,
    write_constituents,
)

T0 = datetime(2026, 1, 1, tzinfo=UTC)
SET = [make_constituent("m2", 0.25, 30.0), make_constituent("k1", 0.05, 120.0)]
Z0 = Decimal("0.310")


def _times(days: int, step_minutes: int) -> list[datetime]:
    return [T0 + timedelta(minutes=step_minutes * i) for i in range(days * 24 * 60 // step_minutes)]


def _reference(days: int, shift_m: float = 0.0, delay_minutes: int = 0) -> Reference:
    """SYNTHETIC: heights above LAT predicted from SET, optionally offset or delayed."""
    times = _times(days, 60)
    source = as_datetime64(t - timedelta(minutes=delay_minutes) for t in times)
    heights = predict(SET, source) + float(Z0) + shift_m
    fine = _times(days, 1)
    fine_heights = predict(SET, as_datetime64(fine)) + float(Z0)
    events = [
        Event(e.time + timedelta(minutes=delay_minutes), e.height_m + shift_m, e.kind)
        for e in extremes(fine, fine_heights)
    ]
    return Reference(times=times, heights_m=[float(h) for h in heights], events=events)


def test_extremes_find_high_and_low_waters() -> None:
    times = _times(2, 1)
    heights = predict([make_constituent("s2", 0.5, 0.0)], as_datetime64(times))
    found = extremes(times, heights)
    assert [e.kind for e in found[:4]] == ["LW", "HW", "LW", "HW"]
    assert found[0].time == T0 + timedelta(hours=6)
    assert found[1].time == T0 + timedelta(hours=12)


def test_a_perfect_reference_has_no_error() -> None:
    stats = compare(SET, Z0, _reference(31))
    assert stats.rmse_m == pytest.approx(0.0, abs=1e-9)
    assert stats.max_abs_m == pytest.approx(0.0, abs=1e-9)
    assert stats.max_time_error_minutes == 0
    assert stats.unmatched_events == 0
    assert stats.days == pytest.approx(31 - 1 / 24)
    assert Tolerance().passes(stats)


def test_an_offset_and_a_delay_are_measured() -> None:
    stats = compare(SET, Z0, _reference(31, shift_m=0.07, delay_minutes=40))
    assert stats.mean_error_m == pytest.approx(0.07, abs=0.02)
    assert stats.max_time_error_minutes == pytest.approx(40, abs=1)
    checks = Tolerance().checks(stats)
    assert checks["time_error"] is False
    assert checks["duration"] is True


def test_a_short_reference_fails_the_duration_check() -> None:
    stats = compare(SET, Z0, _reference(10))
    assert Tolerance().checks(stats)["duration"] is False


def test_read_reference_reads_heights_and_events(tmp_path: Path) -> None:
    path = tmp_path / "ref.csv"
    path.write_text(
        "time_utc,height_m,event\n"
        "2026-01-01T00:00:00+00:00,0.50,\n"
        "2026-01-01T02:00:00+02:00,0.61,HW\n",
        encoding="utf-8",
    )
    ref = read_reference(path)
    assert ref.times == [T0, T0]
    assert ref.heights_m == [0.5, 0.61]
    assert ref.events == [Event(T0, 0.61, "HW")]


@pytest.mark.parametrize(
    "body",
    [
        "time_utc,height_m\n2026-01-01T00:00:00,0.5\n",  # no offset
        "time_utc,height_m\n2026-01-01T00:00:00+00:00,x\n",
        "time_utc,height_m,event\n2026-01-01T00:00:00+00:00,0.5,XX\n",
        "when,height\n",
    ],
)
def test_read_reference_rejects_what_it_cannot_read(tmp_path: Path, body: str) -> None:
    path = tmp_path / "ref.csv"
    path.write_text(body, encoding="utf-8")
    with pytest.raises(ValueError):
        read_reference(path)


def test_run_writes_the_report_and_the_plot(tmp_path: Path) -> None:
    ref = _reference(31)
    path = tmp_path / "ref.csv"
    lines = ["time_utc,height_m,event"]
    lines += [f"{t.isoformat()},{h}," for t, h in zip(ref.times, ref.heights_m, strict=True)]
    lines += [f"{e.time.isoformat()},{e.height_m},{e.kind}" for e in ref.events]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    set_path = tmp_path / "set.csv"
    write_constituents(set_path, SET)
    report = run(set_path, Z0, path, tmp_path / "out")
    text = report.read_text(encoding="utf-8")
    assert "RMSE" in text and "PASS" in text
    assert (tmp_path / "out" / "validation.png").stat().st_size > 0


def test_the_nearest_ocean_cell_skips_land() -> None:
    lats = np.array([31.0, 31.5])
    lons = np.array([31.5, 32.0])
    ocean = np.array([[False, True], [False, False]])  # only (31.0, 32.0) is sea
    cell = nearest_ocean_cell(lats, lons, ocean, latitude=31.46, longitude=31.76)
    assert (cell.latitude, cell.longitude) == (31.0, 32.0)
    assert cell.distance_km == pytest.approx(56.4, abs=1.0)


def test_no_ocean_cell_is_an_error() -> None:
    with pytest.raises(ValueError, match="no ocean cell"):
        nearest_ocean_cell(np.array([1.0]), np.array([1.0]), np.array([[False]]), 1.0, 1.0)
