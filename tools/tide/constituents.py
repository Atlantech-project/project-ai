"""Tidal constituent sets ready for onboarding, prediction with pyTMD, and LAT (AI-021).

A set is what `tide_constituents` stores: code, amplitude (m), Greenwich phase lag (degrees, in
[0, 360)) and speed (degrees per hour, > 0), rounded to the column scales. Predictions and LAT
are computed from the set *as stored*, so A2 (AI-042) reproduces them from the same rows.

Prediction (pyTMD `predict.time_series`): h(t) = sum of f * A * cos(V + u - g), with the
nodal corrections of the model's family (`FES` for EOT20) and no inferred minor constituents
(only the stored rows), Delta T = 0. Heights are relative to the model's mean sea level; the
height above LAT is h(t) + Z0 (DEC-27).
"""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import ROUND_HALF_EVEN, Decimal
from math import degrees
from typing import Final

import numpy as np
import numpy.typing as npt
import pyTMD.constituents
import pyTMD.predict
import xarray as xr

CORRECTIONS: Final = "FES"  # pyTMD's corrections family for the FES-netcdf format (EOT20)
EPOCH: Final = np.datetime64("1992-01-01T00:00:00", "ns")  # pyTMD's time origin (days)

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


def _dataset(constituents: Sequence[Constituent]) -> xr.Dataset:
    """The set as pyTMD harmonic constants: hc = A * exp(-i g), in metres."""
    data = {}
    for c in constituents:
        hc = float(c.amplitude_m) * np.exp(-1j * np.radians(float(c.phase_lag_deg)))
        data[pytmd_name(c.code)] = xr.DataArray(hc, attrs={"units": "m"})
    return xr.Dataset(data)


def as_datetime64(times: Iterable[datetime]) -> npt.NDArray[np.datetime64]:
    """Aware datetimes as naive-UTC `datetime64[ns]` (numpy has no time zones)."""
    values = []
    for t in times:
        if t.utcoffset() is None:
            raise ValueError(f"time {t!r} is not timezone-aware")
        values.append(np.datetime64(t.astimezone(UTC).replace(tzinfo=None), "ns"))
    return np.array(values, dtype="datetime64[ns]")


def predict(
    constituents: Sequence[Constituent], times: npt.NDArray[np.datetime64]
) -> npt.NDArray[np.float64]:
    """Heights relative to mean sea level (m) at UTC `times` (`datetime64`, naive = UTC)."""
    if not constituents:
        raise ValueError("no constituents to predict from")
    days = (times.astype("datetime64[ns]") - EPOCH) / np.timedelta64(1, "D")
    series = pyTMD.predict.time_series(
        np.atleast_1d(days), _dataset(constituents), corrections=CORRECTIONS
    )
    return np.asarray(series.values, dtype=np.float64)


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
