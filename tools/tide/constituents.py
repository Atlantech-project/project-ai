"""Tidal constituent sets ready for onboarding, prediction with pyTMD, and LAT (AI-021).

A set is what `tide_constituents` stores: code, amplitude (m), Greenwich phase lag (degrees, in
[0, 360)) and speed (degrees per hour, > 0), rounded to the column scales. Predictions and LAT
are computed from the set *as stored*, so A2 (AI-042) reproduces them from the same rows.

Prediction (pyTMD `predict.time_series`): h(t) = sum of f * A * cos(V + u - g), with the
nodal corrections of the model's family (`FES` for EOT20) and no inferred minor constituents
(only the stored rows), Delta T = 0. Heights are relative to the model's mean sea level; the
height above LAT is h(t) + Z0 (DEC-27).

Self-consistency (no external reference table, by instruction of 2026-12-07): the stored set must
reproduce pyTMD's own prediction from the unrounded model constants at the same cell, within the
error that rounding to the column scales can cause and nothing more (`rounding_bound`).
"""

import csv
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import ROUND_HALF_EVEN, Decimal
from math import degrees, radians
from pathlib import Path
from typing import Final

import numpy as np
import numpy.typing as npt
import pyTMD.constituents
import pyTMD.predict
import xarray as xr

CORRECTIONS: Final = "FES"  # pyTMD's corrections family for the FES-netcdf format (EOT20)
EPOCH: Final = np.datetime64("1992-01-01T00:00:00", "ns")  # pyTMD's time origin (days)
MJD_EPOCH: Final = 48622.0  # Modified Julian Day of EPOCH (1992-01-01), as pyTMD uses it
SET_COLUMNS: Final = ("constituent_code", "amplitude", "phase_lag", "speed_deg_per_hour")

# EOT20's 17 constituents (pyTMD names) and their database codes (`constituent_code`).
EOT20_CODES: Final[dict[str, str]] = {
    "2n2": "2N2",
    "j1": "J1",
    "k1": "K1",
    "k2": "K2",
    "m2": "M2",
    "m4": "M4",
    "mf": "Mf",
    "mm": "Mm",
    "n2": "N2",
    "o1": "O1",
    "p1": "P1",
    "q1": "Q1",
    "s1": "S1",
    "s2": "S2",
    "sa": "Sa",
    "ssa": "Ssa",
    "t2": "T2",
}
_BY_CODE: Final = {code: name for name, code in EOT20_CODES.items()}

AMPLITUDE: Final = Decimal("0.0001")  # decimal(8,4)
PHASE: Final = Decimal("0.001")  # decimal(7,3)
SPEED: Final = Decimal("0.000001")  # decimal(10,6)
Z0_SCALE: Final = Decimal("0.001")  # mm, the scale of environment_forecast_points.sea_level
# Largest rounding error of a stored value: half a unit of its last decimal place.
AMPLITUDE_ROUNDING_M: Final = float(AMPLITUDE) / 2  # 0.00005 m
PHASE_ROUNDING_DEG: Final = float(PHASE) / 2  # 0.0005 degrees


def db_code(name: str) -> str:
    try:
        return EOT20_CODES[name]
    except KeyError:
        raise ValueError(f"unknown constituent {name!r}") from None


def pytmd_name(code: str) -> str:
    try:
        return _BY_CODE[code]
    except KeyError:
        raise ValueError(f"unknown constituent code {code!r}") from None


@dataclass(frozen=True)
class Constituent:
    """One `tide_constituents` row (without its set id)."""

    code: str
    amplitude_m: Decimal
    phase_lag_deg: Decimal
    speed_deg_per_hour: Decimal

    def __post_init__(self) -> None:  # `chk_tc_values` and the column sizes
        if not 0 < len(self.code) <= 10:
            raise ValueError(f"constituent code {self.code!r} must be 1 to 10 characters")
        if self.amplitude_m < 0:
            raise ValueError(f"{self.code}: amplitude must be >= 0")
        if not 0 <= self.phase_lag_deg < 360:
            raise ValueError(f"{self.code}: phase lag must be in [0, 360)")
        if self.speed_deg_per_hour <= 0:
            raise ValueError(f"{self.code}: speed must be > 0")


def speed_deg_per_hour(name: str) -> Decimal:
    """The constituent's speed from pyTMD, in degrees per hour, at the column scale."""
    omega = float(pyTMD.constituents.frequency([name], corrections=CORRECTIONS)[0])  # rad/s
    return Decimal(repr(degrees(omega) * 3600)).quantize(SPEED, rounding=ROUND_HALF_EVEN)


def make_constituent(name: str, amplitude_m: float, phase_deg: float) -> Constituent:
    """A row from model values: rounded to the column scales, phase put in [0, 360)."""
    phase = Decimal(repr(phase_deg % 360.0)).quantize(PHASE, rounding=ROUND_HALF_EVEN)
    if phase == 360:
        phase = Decimal("0.000")
    return Constituent(
        code=db_code(name),
        amplitude_m=Decimal(repr(amplitude_m)).quantize(AMPLITUDE, rounding=ROUND_HALF_EVEN),
        phase_lag_deg=phase,
        speed_deg_per_hour=speed_deg_per_hour(name),
    )


def harmonics(constituents: Sequence[Constituent]) -> dict[str, complex]:
    """The set as pyTMD harmonic constants: hc = A * exp(-i g), in metres, by pyTMD name."""
    return {
        pytmd_name(c.code): complex(
            float(c.amplitude_m) * np.exp(-1j * np.radians(float(c.phase_lag_deg)))
        )
        for c in constituents
    }


def _dataset(hc: Mapping[str, complex]) -> xr.Dataset:
    return xr.Dataset({name: xr.DataArray(v, attrs={"units": "m"}) for name, v in hc.items()})


def _days(times: npt.NDArray[np.datetime64]) -> npt.NDArray[np.float64]:
    days = (times.astype("datetime64[ns]") - EPOCH) / np.timedelta64(1, "D")
    return np.atleast_1d(np.asarray(days, dtype=np.float64))


def as_datetime64(times: Iterable[datetime]) -> npt.NDArray[np.datetime64]:
    """Aware datetimes as naive-UTC `datetime64[ns]` (numpy has no time zones)."""
    values = []
    for t in times:
        if t.utcoffset() is None:
            raise ValueError(f"time {t!r} is not timezone-aware")
        values.append(np.datetime64(t.astimezone(UTC).replace(tzinfo=None), "ns"))
    return np.array(values, dtype="datetime64[ns]")


def predict_harmonics(
    hc: Mapping[str, complex], times: npt.NDArray[np.datetime64]
) -> npt.NDArray[np.float64]:
    """Heights relative to mean sea level (m) from harmonic constants, at UTC `times`."""
    if not hc:
        raise ValueError("no constituents to predict from")
    series = pyTMD.predict.time_series(_days(times), _dataset(hc), corrections=CORRECTIONS)
    return np.asarray(series.values, dtype=np.float64)


def predict(
    constituents: Sequence[Constituent], times: npt.NDArray[np.datetime64]
) -> npt.NDArray[np.float64]:
    """Heights relative to mean sea level (m) at UTC `times` (`datetime64`, naive = UTC)."""
    if not constituents:
        raise ValueError("no constituents to predict from")
    return predict_harmonics(harmonics(constituents), times)


def nodal_factors(
    names: Sequence[str], times: npt.NDArray[np.datetime64]
) -> npt.NDArray[np.float64]:
    """pyTMD's nodal factors f, shape (time, constituent), as `predict` applies them."""
    _, pf, _ = pyTMD.constituents.arguments(
        _days(times) + MJD_EPOCH, list(names), corrections=CORRECTIONS
    )
    return np.asarray(pf, dtype=np.float64)


def rounding_bound(
    constituents: Sequence[Constituent], times: npt.NDArray[np.datetime64]
) -> npt.NDArray[np.float64]:
    """The largest height error (m) that rounding to the column scales can cause, per time.

    Each term f*A*cos(theta - g) moves by at most f*dA when A is off by dA, and by at most
    f*A*dg (radians) when g is off by dg. With dA = 0.00005 m and dg = 0.0005 degrees (half
    of the last stored decimal) the bound is sum over constituents of f * (dA + (A + dA) * dg).
    The stored speed is not used by the prediction, so its rounding adds nothing.
    """
    f = nodal_factors([pytmd_name(c.code) for c in constituents], times)
    per = np.array(
        [
            AMPLITUDE_ROUNDING_M
            + (float(c.amplitude_m) + AMPLITUDE_ROUNDING_M) * radians(PHASE_ROUNDING_DEG)
            for c in constituents
        ]
    )
    return np.asarray(f @ per, dtype=np.float64)


@dataclass(frozen=True)
class SelfConsistency:
    start: datetime
    days: int
    step_minutes: int
    max_abs_m: float  # largest |stored-set prediction - model prediction|
    rms_m: float
    max_bound_m: float  # largest rounding bound over the period
    passed: bool  # every step within its own bound


def check_self_consistency(
    constituents: Sequence[Constituent],
    model_hc: Mapping[str, complex],
    start: datetime,
    days: int = 30,
    step_minutes: int = 10,
) -> SelfConsistency:
    """Compare the stored set with the unrounded model constants at the same cell."""
    if start.utcoffset() is None:
        raise ValueError("start must be timezone-aware UTC")
    if sorted(model_hc) != sorted(pytmd_name(c.code) for c in constituents):
        raise ValueError("the stored set and the model constants have different constituents")
    first = start.astimezone(UTC)
    count = days * 24 * 60 // step_minutes
    times = as_datetime64(first + timedelta(minutes=step_minutes * i) for i in range(count))
    diff = predict(constituents, times) - predict_harmonics(model_hc, times)
    bound = rounding_bound(constituents, times)
    return SelfConsistency(
        start=first,
        days=days,
        step_minutes=step_minutes,
        max_abs_m=float(np.max(np.abs(diff))),
        rms_m=float(np.sqrt(np.mean(diff**2))),
        max_bound_m=float(np.max(bound)),
        passed=bool(np.all(np.abs(diff) <= bound + 1e-12)),
    )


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


@dataclass(frozen=True)
class LowestAstronomicalTide:
    lat_m: float  # lowest predicted height relative to mean sea level (<= 0)
    at: datetime  # when it occurs (UTC)
    z0_m: Decimal  # mean sea level above LAT = -lat_m, in mm
    period_start: datetime
    period_end: datetime
    step_minutes: int


def lowest_astronomical_tide(
    constituents: Sequence[Constituent],
    start: datetime,
    years: float = 18.61,
    step_minutes: int = 10,
) -> LowestAstronomicalTide:
    """LAT over `years` (a full nodal cycle, 18.61 years, by default), sampled every step."""
    if start.utcoffset() is None:
        raise ValueError("start must be timezone-aware UTC")
    first = start.astimezone(UTC)
    end = first + timedelta(days=365.25 * years)
    lowest, lowest_at = np.inf, first
    for chunk_start, times in _chunks(first, end, step_minutes):
        heights = predict(constituents, times)
        index = int(np.argmin(heights))
        if heights[index] < lowest:
            lowest = float(heights[index])
            lowest_at = chunk_start + timedelta(minutes=step_minutes * index)
    z0 = Decimal(repr(-lowest)).quantize(Z0_SCALE, rounding=ROUND_HALF_EVEN)
    return LowestAstronomicalTide(lowest, lowest_at, z0, first, end, step_minutes)


def _chunks(
    start: datetime, end: datetime, step_minutes: int, days: int = 365
) -> Iterable[tuple[datetime, npt.NDArray[np.datetime64]]]:
    """Time grids of at most `days` each, so memory stays small over 18.6 years."""
    step = timedelta(minutes=step_minutes)
    origin = np.datetime64(start.replace(tzinfo=None), "ns")
    total = int((end - start) / step) + 1
    per_chunk = int(timedelta(days=days) / step)
    for offset in range(0, total, per_chunk):
        count = min(per_chunk, total - offset)
        grid = origin + np.arange(offset, offset + count) * np.timedelta64(step_minutes, "m")
        yield start + step * offset, grid
