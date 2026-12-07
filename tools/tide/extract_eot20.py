"""Extract the EOT20 constituents at a port and write the onboarding set (AI-021, DEC-27).

    uv run python -m tools.tide.extract_eot20 --model-dir <dir holding EOT20/ocean_tides> \\
        --latitude 31.46 --longitude 31.76 --label EOT20_DAMIETTA_V1 --out data/tide

EOT20 (DGFI-TUM, SEANOE, doi:10.17882/79489, CC BY 4.0) is read with pyTMD's model database
entry. The constants are interpolated bilinearly at the position; when the position is masked
as land in the model, the nearest ocean cell is used and recorded. The model files are never
committed: they stay outside the repository.
"""

import argparse
import json
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import numpy as np
import numpy.typing as npt
import pyTMD.io

from tools.tide.constituents import (
    CORRECTIONS,
    EOT20_CODES,
    Constituent,
    LowestAstronomicalTide,
    SelfConsistency,
    check_self_consistency,
    lowest_astronomical_tide,
    make_constituent,
    write_constituents,
)

MODEL: Final = "EOT20"
DOI: Final = "https://doi.org/10.17882/79489"
DOWNLOAD: Final = "https://www.seanoe.org/data/00683/79489/data/85762.zip"
EARTH_RADIUS_KM: Final = 6371.0
SEARCH_DEG: Final = 1.0  # window searched for the nearest ocean cell (EOT20 grid: 0.125 deg)


@dataclass(frozen=True)
class Cell:
    latitude: float
    longitude: float
    distance_km: float


def nearest_ocean_cell(
    lats: npt.NDArray[np.float64],
    lons: npt.NDArray[np.float64],
    ocean: npt.NDArray[np.bool_],
    latitude: float,
    longitude: float,
) -> Cell:
    """The ocean cell (`ocean[lat_index, lon_index]`) nearest to the position (haversine)."""
    rows, cols = np.nonzero(ocean)
    if rows.size == 0:
        raise ValueError("no ocean cell in the model grid")
    p1, p2 = np.radians(latitude), np.radians(lats[rows])
    dlat, dlon = p2 - p1, np.radians(lons[cols] - longitude)
    a = np.sin(dlat / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dlon / 2) ** 2
    d = 2 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(a))
    k = int(np.argmin(d))
    return Cell(float(lats[rows[k]]), float(lons[cols[k]]), float(d[k]))


@dataclass(frozen=True)
class Extraction:
    constituents: list[Constituent]
    method: str
    cell: Cell | None  # the ocean cell used when the position is land, else None
    model_hc: dict[str, complex]  # the unrounded model constants at that point (m), by name


def extract(model_dir: Path, latitude: float, longitude: float) -> Extraction:
    model = pyTMD.io.model(model_dir, compressed=False).from_database(MODEL)
    ds = model.open_dataset(group="z")
    names = [str(n) for n in ds.tmd.constituents]
    if sorted(names) != sorted(EOT20_CODES):
        raise ValueError(f"unexpected EOT20 constituents: {names}")
    point = ds.tmd.interp(np.atleast_1d(longitude), np.atleast_1d(latitude))
    method = "bilinear interpolation at the position"
    cell = None
    if any(bool(np.isnan(point[n].values).any()) for n in names):
        window = ds.sel(
            y=slice(latitude - SEARCH_DEG, latitude + SEARCH_DEG),
            x=slice(longitude - SEARCH_DEG, longitude + SEARCH_DEG),
        )
        ocean = np.all([~np.isnan(np.asarray(window[n].values)) for n in names], axis=0)
        cell = nearest_ocean_cell(
            np.asarray(window["y"].values, dtype=np.float64),
            np.asarray(window["x"].values, dtype=np.float64),
            ocean,
            latitude,
            longitude,
        )
        point = ds.sel(x=cell.longitude, y=cell.latitude)
        method = "nearest ocean cell: the position is land (NaN) in the model grid"
    constituents = []
    model_hc: dict[str, complex] = {}
    for name in names:
        amplitude = float(np.asarray(point[name].tmd.amplitude.values).ravel()[0])
        phase = float(np.asarray(point[name].tmd.phase.values).ravel()[0])
        unit = str(point[name].attrs.get("units", ""))
        if unit not in ("m", "meter", "meters", "metre", "metres"):
            raise ValueError(f"{name}: amplitude unit {unit!r} is not metres")
        constituents.append(make_constituent(name, amplitude, phase))
        model_hc[name] = complex(np.asarray(point[name].values).ravel()[0])
    return Extraction(sorted(constituents, key=lambda c: c.code), method, cell, model_hc)


def provenance(
    extraction: Extraction,
    label: str,
    latitude: float,
    longitude: float,
    epoch: datetime,
    lat_result: LowestAstronomicalTide,
    consistency: SelfConsistency,
    pytmd_version: str,
) -> dict[str, object]:
    return {
        "version_label": label,
        "datum_reference": "LAT",
        "source": "EOT20 global ocean tide model (DGFI-TUM), ocean tides, read with pyTMD",
        "doi": DOI,
        "download": DOWNLOAD,
        "licence": "CC BY 4.0 (credit: Hart-Davis et al., EOT20, DGFI-TUM, SEANOE)",
        "pytmd_version": pytmd_version,
        "nodal_corrections": CORRECTIONS,
        "minor_constituents_inferred": False,
        "position": {"latitude": latitude, "longitude": longitude},
        "extraction": extraction.method,
        "model_cell": None
        if extraction.cell is None
        else {
            "latitude": extraction.cell.latitude,
            "longitude": extraction.cell.longitude,
            "distance_km": round(extraction.cell.distance_km, 2),
        },
        "constituents": [c.code for c in extraction.constituents],
        "phase": "Greenwich phase lag g, degrees in [0, 360); h = sum f A cos(V + u - g)",
        "heights": "prediction relative to the model's mean sea level; above LAT = h + z0_m",
        "lat_epoch": {
            "start": lat_result.period_start.isoformat(),
            "end": lat_result.period_end.isoformat(),
            "step_minutes": lat_result.step_minutes,
        },
        "lat_relative_to_msl_m": round(lat_result.lat_m, 4),
        "lat_at": lat_result.at.isoformat(),
        "z0_m": str(lat_result.z0_m),
        "self_consistency": {
            "check": "stored set (column precision) vs pyTMD prediction from the unrounded "
            "model constants at the same cell; bound = sum f (0.00005 m + A x 0.0005 deg)",
            "start": consistency.start.isoformat(),
            "days": consistency.days,
            "step_minutes": consistency.step_minutes,
            "max_abs_m": round(consistency.max_abs_m, 7),
            "rms_m": round(consistency.rms_m, 7),
            "max_rounding_bound_m": round(consistency.max_bound_m, 7),
            "passed": consistency.passed,
        },
        "computed_on": epoch.date().isoformat(),
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Extract EOT20 constants at a port (AI-021)")
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--latitude", type=float, required=True)
    parser.add_argument("--longitude", type=float, required=True)
    parser.add_argument("--label", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--lat-start", default="2026-01-01T00:00:00+00:00")
    args = parser.parse_args(argv)
    extraction = extract(args.model_dir, args.latitude, args.longitude)
    start = datetime.fromisoformat(args.lat_start)
    lat_result = lowest_astronomical_tide(extraction.constituents, start)
    consistency = check_self_consistency(extraction.constituents, extraction.model_hc, start)
    if not consistency.passed:
        raise SystemExit(f"self-consistency check failed: {consistency}")
    args.out.mkdir(parents=True, exist_ok=True)
    write_constituents(args.out / f"{args.label}.csv", extraction.constituents)
    record = provenance(
        extraction,
        args.label,
        args.latitude,
        args.longitude,
        datetime.now(UTC),
        lat_result,
        consistency,
        pyTMD.version.version,
    )
    path = args.out / f"{args.label}.json"
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
