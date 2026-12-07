# data/tide · tidal constituent sets for onboarding (AI-021, DEC-27)

## EOT20_DAMIETTA_V1

| | |
|---|---|
| Files | `EOT20_DAMIETTA_V1.csv` (the `tide_constituents` rows) and `EOT20_DAMIETTA_V1.json` (provenance) |
| Source | EOT20 global ocean tide model, DGFI-TUM (Hart-Davis et al., 2021), ocean tides, 17 constituents; https://doi.org/10.17882/79489 (SEANOE) |
| Licence | CC BY 4.0: credit EOT20 / DGFI-TUM when the constants or predictions are shown |
| Read with | pyTMD 3.1.0, `FES` nodal corrections, no inferred minor constituents, ΔT = 0 |
| Position | Damietta 31.46 N, 31.76 E (DEC-21). This position is land in the 0.125° EOT20 grid, so the nearest ocean cell is used: **31.500 N, 31.750 E, 4.55 km away** |
| Datum | `datum_reference` = `LAT`. The constants give heights about the model's mean sea level. The height above LAT is the prediction plus **Z0 = 0.243 m** |
| LAT | -0.2433 m below MSL (2038-03-21 02:20 UTC). It is the minimum of a prediction from the stored (rounded) set over 18.61 years from 2026-01-01T00:00Z, at 10-minute steps |
| Phase | Greenwich phase lag g, degrees in [0, 360): h = Σ f·A·cos(V + u − g) |

**Checks.**
- The stored set reproduces pyTMD's own prediction from the model cell within 0.17 mm (RMS 0.07 mm) over 30 days from 2026-12-01. The difference is rounding to the column scales.
- Tidal range at the cell over those 30 days: -0.194 m to +0.221 m about MSL.

**Validation against ADMIRALTY: NOT RUN.** `_local_scripts/damietta_admiralty.csv` was not available on 2026-12-07. With it, run:

```
uv run python -m tools.tide.validate --set data/tide/EOT20_DAMIETTA_V1.csv \
    --provenance data/tide/EOT20_DAMIETTA_V1.json \
    --reference <damietta_admiralty.csv> --out <report dir>
```

The reference CSV has columns `time_utc` (ISO 8601 with offset), `height_m` (above chart datum) and an optional `event` (`HW`/`LW`). The report gives RMSE, the maximum absolute error, the high- and low-water time errors and the duration, with a plot. They are judged against DEC-30 TR-07, approved by the AI Team on 2026-12-07: RMSE ≤ 0.05 m, max ≤ 0.10 m, times within 30 min, at least 30 days.

**Re-creating the set.** Download the EOT20 ocean tides (`85762.zip` on SEANOE; only the inner `ocean_tides.zip` is needed) to a folder outside the repository, so that it holds `EOT20/ocean_tides/*.nc`. Then run:

```
uv run python -m tools.tide.extract_eot20 --model-dir <folder> --latitude 31.46 --longitude 31.76 \
    --label EOT20_DAMIETTA_V1 --out data/tide
```

The model files are never committed.
