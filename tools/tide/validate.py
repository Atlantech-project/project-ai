"""Validate a constituent set against a reference tide table (AI-021).

    uv run python -m tools.tide.validate --set data/tide/<label>.csv \\
        --provenance data/tide/<label>.json --reference <reference.csv> --out <dir>

The reference is a CSV with `time_utc` (ISO 8601 with an offset), `height_m` (metres above
chart datum, taken as LAT) and an optional `event` (`HW`, `LW` or empty). DEC-27 names
ADMIRALTY predictions for Damietta (EasyTide or NP202) over at least 30 days.

Statistics: height errors (reference minus prediction above LAT) at every reference time, and
the time error of each reference high or low water against the nearest predicted extreme of the
same kind within 3 h (predicted on a 1-minute grid). The tolerance is DEC-30 TR-07, still a
**Proposed** change (RMSE <= 0.05 m, max abs <= 0.10 m, times within 30 min, >= 30 days).
"""

import argparse
import csv
import json
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Final

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402 (after selecting the non-interactive backend)
import numpy as np  # noqa: E402
import numpy.typing as npt  # noqa: E402

from tools.tide.constituents import Constituent, as_datetime64, predict  # noqa: E402

EVENT_KINDS: Final = ("HW", "LW")
MATCH_WINDOW: Final = timedelta(hours=3)
SET_COLUMNS: Final = ("constituent_code", "amplitude", "phase_lag", "speed_deg_per_hour")


@dataclass(frozen=True)
class Event:
    time: datetime
    height_m: float
    kind: str  # HW or LW


@dataclass(frozen=True)
class Reference:
    times: list[datetime]
    heights_m: list[float]
    events: list[Event] = field(default_factory=list)


@dataclass(frozen=True)
class Stats:
    points: int
    days: float
    rmse_m: float
    max_abs_m: float
    mean_error_m: float
    events: int
    unmatched_events: int
    max_time_error_minutes: float | None
    mean_abs_time_error_minutes: float | None


@dataclass(frozen=True)
class Tolerance:
    """DEC-30 TR-07 values as written in its Proposed change (not yet approved)."""

    rmse_m: float = 0.05
    max_abs_m: float = 0.10
    time_minutes: float = 30.0
    min_days: float = 30.0

    def checks(self, stats: Stats) -> dict[str, bool]:
        timed = stats.max_time_error_minutes
        return {
            "rmse": stats.rmse_m <= self.rmse_m,
            "max_abs": stats.max_abs_m <= self.max_abs_m,
            "time_error": timed is not None
            and stats.unmatched_events == 0
            and timed <= self.time_minutes,
            "duration": stats.days >= self.min_days,
        }

    def passes(self, stats: Stats) -> bool:
        return all(self.checks(stats).values())


def _aware(text: str) -> datetime:
    value = datetime.fromisoformat(text)
    if value.utcoffset() is None:
        raise ValueError(f"time {text!r} has no UTC offset")
    return value


def read_reference(path: Path) -> Reference:
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if not {"time_utc", "height_m"} <= set(reader.fieldnames or ()):
            raise ValueError(f"{path}: needs the columns time_utc and height_m")
        times: list[datetime] = []
        heights: list[float] = []
        events: list[Event] = []
        for row in reader:
            time = _aware(row["time_utc"])
            height = float(row["height_m"])
            kind = (row.get("event") or "").strip()
            if kind and kind not in EVENT_KINDS:
                raise ValueError(f"{path}: unknown event {kind!r}")
            times.append(time)
            heights.append(height)
            if kind:
                events.append(Event(time, height, kind))
    return Reference(times, heights, events)


def extremes(times: Sequence[datetime], heights: npt.NDArray[np.float64]) -> list[Event]:
    """Local maxima (HW) and minima (LW) of a series, ends excluded."""
    found = []
    for i in range(1, len(heights) - 1):
        before, here, after = heights[i - 1], heights[i], heights[i + 1]
        if here > before and here >= after:
            found.append(Event(times[i], float(here), "HW"))
        elif here < before and here <= after:
            found.append(Event(times[i], float(here), "LW"))
    return found


def compare(constituents: Sequence[Constituent], z0_m: Decimal, reference: Reference) -> Stats:
    predicted = predict(constituents, as_datetime64(reference.times)) + float(z0_m)
    errors = np.asarray(reference.heights_m) - predicted
    span = max(reference.times) - min(reference.times)
    time_errors, unmatched = _time_errors(constituents, z0_m, reference)
    return Stats(
        points=len(errors),
        days=span / timedelta(days=1),
        rmse_m=float(np.sqrt(np.mean(errors**2))),
        max_abs_m=float(np.max(np.abs(errors))),
        mean_error_m=float(np.mean(errors)),
        events=len(reference.events),
        unmatched_events=unmatched,
        max_time_error_minutes=max(time_errors) if time_errors else None,
        mean_abs_time_error_minutes=(sum(time_errors) / len(time_errors)) if time_errors else None,
    )


def _time_errors(
    constituents: Sequence[Constituent], z0_m: Decimal, reference: Reference
) -> tuple[list[float], int]:
    if not reference.events:
        return [], 0
    moments = reference.times + [e.time for e in reference.events]
    start = min(moments) - MATCH_WINDOW
    minutes = int((max(moments) + MATCH_WINDOW - start) / timedelta(minutes=1)) + 1
    grid = [start + timedelta(minutes=i) for i in range(minutes)]
    predicted = extremes(grid, predict(constituents, as_datetime64(grid)) + float(z0_m))
    errors: list[float] = []
    unmatched = 0
    for event in reference.events:
        candidates = [
            abs(p.time - event.time) / timedelta(minutes=1)
            for p in predicted
            if p.kind == event.kind and abs(p.time - event.time) <= MATCH_WINDOW
        ]
        if candidates:
            errors.append(min(candidates))
        else:
            unmatched += 1
    return errors, unmatched


def write_constituents(path: Path, constituents: Sequence[Constituent]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(SET_COLUMNS)
        for c in constituents:
            writer.writerow([c.code, c.amplitude_m, c.phase_lag_deg, c.speed_deg_per_hour])


def read_constituents(path: Path) -> list[Constituent]:
    with path.open(encoding="utf-8", newline="") as handle:
        return [
            Constituent(
                row["constituent_code"],
                Decimal(row["amplitude"]),
                Decimal(row["phase_lag"]),
                Decimal(row["speed_deg_per_hour"]),
            )
            for row in csv.DictReader(handle)
        ]


def run(set_path: Path, z0_m: Decimal, reference_path: Path, out: Path) -> Path:
    """Compare, then write `validation.md` and `validation.png` into `out`."""
    constituents = read_constituents(set_path)
    reference = read_reference(reference_path)
    stats = compare(constituents, z0_m, reference)
    tolerance = Tolerance()
    checks = tolerance.checks(stats)
    out.mkdir(parents=True, exist_ok=True)
    _plot(constituents, z0_m, reference, out / "validation.png")
    lines = [
        "# Tide validation (AI-021)",
        "",
        f"- Constituent set: `{set_path.name}` ({len(constituents)} constituents), Z0 {z0_m} m",
        f"- Reference: `{reference_path.name}`, {stats.points} heights over {stats.days:.2f} days, "
        f"{stats.events} high and low waters",
        "- Tolerance: DEC-30 TR-07 as **Proposed** (not yet approved)",
        "",
        "| Statistic | Value | Proposed TR-07 | Result |",
        "|---|---|---|---|",
        f"| RMSE | {stats.rmse_m:.4f} m | <= {tolerance.rmse_m} m | {_word(checks['rmse'])} |",
        f"| Max abs error | {stats.max_abs_m:.4f} m | <= {tolerance.max_abs_m} m | "
        f"{_word(checks['max_abs'])} |",
        f"| Mean error (reference - prediction) | {stats.mean_error_m:.4f} m | | |",
        f"| Max HW/LW time error | {_minutes(stats.max_time_error_minutes)} | "
        f"<= {tolerance.time_minutes:g} min | {_word(checks['time_error'])} |",
        f"| Mean abs HW/LW time error | {_minutes(stats.mean_abs_time_error_minutes)} | | |",
        f"| Unmatched HW/LW | {stats.unmatched_events} | 0 | |",
        f"| Duration | {stats.days:.2f} days | >= {tolerance.min_days:g} days | "
        f"{_word(checks['duration'])} |",
        "",
        f"Overall: **{_word(tolerance.passes(stats))}**",
        "",
        "![validation](validation.png)",
        "",
    ]
    report = out / "validation.md"
    report.write_text("\n".join(lines), encoding="utf-8")
    return report


def _word(ok: bool) -> str:
    return "PASS" if ok else "FAIL"


def _minutes(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.0f} min"


def _plot(
    constituents: Sequence[Constituent], z0_m: Decimal, reference: Reference, path: Path
) -> None:
    times = as_datetime64(reference.times)
    predicted = predict(constituents, times) + float(z0_m)
    observed = np.asarray(reference.heights_m)
    figure, (top, bottom) = plt.subplots(2, 1, figsize=(11, 6), sharex=True)
    top.plot(times, observed, ".", markersize=2, label="reference")
    top.plot(times, predicted, "-", linewidth=0.8, label="pyTMD (set + Z0)")
    top.set_ylabel("height above LAT (m)")
    top.legend(loc="upper right")
    bottom.plot(times, observed - predicted, "-", linewidth=0.8)
    bottom.axhline(0, color="grey", linewidth=0.5)
    bottom.set_ylabel("reference - prediction (m)")
    figure.tight_layout()
    figure.savefig(path, dpi=110)
    plt.close(figure)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a tide constituent set (AI-021)")
    parser.add_argument("--set", type=Path, required=True)
    parser.add_argument("--provenance", type=Path, required=True, help="holds z0_m")
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    if not args.reference.exists():
        print(f"reference {args.reference} not found: validation NOT RUN")
        return 2
    z0 = Decimal(str(json.loads(args.provenance.read_text(encoding="utf-8"))["z0_m"]))
    print(run(args.set, z0, args.reference, args.out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
