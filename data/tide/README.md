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

**Self-consistency check (the only check; there is no external reference table, by the AI Team's instruction of 2026-12-07).** The stored set, at the column precision, must reproduce pyTMD's own prediction from the unrounded EOT20 constants at the same cell. The allowed difference comes only from that rounding:
- an amplitude stored to 4 decimals is off by at most 0.00005 m;
- a phase stored to 3 decimals is off by at most 0.0005°;
- so each constituent moves the height by at most f·(0.00005 m + A·0.0005°) (in radians). The bound is the sum over the 17 constituents, with pyTMD's nodal factor f at each time step.
- The stored speed is not used by the prediction, so it adds nothing.

Result, in `EOT20_DAMIETTA_V1.json` (`self_consistency`), over 30 days from 2026-01-01T00:00Z at 10-minute steps: largest difference **0.154 mm** (RMS 0.063 mm), against a largest bound of **0.906 mm**. Every step is within its own bound: **passed**. The extraction stops with an error if the check fails.

**Re-creating the set.** Download the EOT20 ocean tides (`85762.zip` on SEANOE; only the inner `ocean_tides.zip` is needed) to a folder outside the repository, so that it holds `EOT20/ocean_tides/*.nc`. Then run:

```
uv run python -m tools.tide.extract_eot20 --model-dir <folder> --latitude 31.46 --longitude 31.76 \
    --label EOT20_DAMIETTA_V1 --out data/tide
```

The model files are never committed. The command also re-runs the self-consistency check and writes its result into the provenance file.
