# part1/providers · weather and marine providers (AI-020)

Adapters for A1 ingestion. DEC-26 (Closed 2026-12-06) chose **Open-Meteo** as PRIMARY and **Stormglass** as SECONDARY. Each adapter returns a `ForecastResult` (`result.py`) mapped to one `forecast_runs` row and its `environment_forecast_points` rows. Scheduling, retries, the switch between providers and the database writes belong to AI-040 and AI-041.

## Provider evaluation

The sources are the providers' own documentation, read on 2026-12-06, and Open-Meteo answers recorded for Damietta on 2026-12-06.

| | Open-Meteo (PRIMARY) | Stormglass (SECONDARY) |
|---|---|---|
| APIs used | Forecast API `/v1/forecast` (wind, visibility) and Marine API `/v1/marine` (waves, current, sea level) | Weather point API `/v2/weather/point`, one request per point |
| Variables used | `wind_speed_10m`, `wind_gusts_10m` (maximum over the preceding hour), `wind_direction_10m`, `visibility`; `wave_height`, `wave_period`, `wave_direction`, `ocean_current_velocity`, `ocean_current_direction`, `sea_level_height_msl` | `windSpeed`, `gust`, `windDirection`, `visibility`; `waveHeight`, `wavePeriod`, `waveDirection`, `currentSpeed`, `currentDirection`, `seaLevel` |
| Units | Listed in `hourly_units` and read from each answer. Defaults: wind and current in km/h (selectable: m/s, kn, mph), visibility in m, waves and sea level in m, period in s | Fixed by the documentation, not in the answer: wind, gust and current in m/s; visibility in km; waves and sea level in m; period in s |
| Directions | Wind and waves: the direction they come from. Current: "where the current is heading towards", which the adapter turns round | Wind, waves and current: "0° indicates … coming from north" |
| Sea level | Above global MSL, tides included ("not the lowest astronomical tide") | "Relative to MSL" |
| Horizon | Forecast up to 16 days; Marine up to 8 days. Steps beyond 8 days have NULL marine fields | Up to 360 h (15 days) for the `sg` source, depending on the dataset |
| Step / update cadence | Hourly. The update cadence depends on the model (GFS every hour, ECMWF every 6 h, ICON every 1 to 6 h; default best match) | Hourly; `sg` updated "every 4 hours (depending on dataset)" |
| Ensembles | A separate Ensemble API (`/v1/ensemble`, Professional plan or higher); not used | None found in the documentation |
| Licence | Data CC BY 4.0: credit "Weather data by Open-Meteo.com". The free API is for non-commercial use only | Free tier "Not for commercial use". The terms page was not retrievable (404 at `/terms-of-service/`) |
| Free quota | Fewer than 10,000 calls a day, 5,000 an hour, 600 a minute | 10 requests a day (one pull = 2 requests) |
| Paid plans | API Standard (1M calls a month), Professional, Enterprise; the published page gave no prices | SMALL €19 a month (500 a day), MEDIUM €49 (5,000), LARGE €129 (25,000); all commercial |
| Coastal accuracy | Tides and currents computed at about 8 km; "Accuracy at coastal areas is limited. This is not suitable for coastal navigation" (checked in AI-043) | Not documented |
| Key | None (free API) | `Authorization` header; the worker reads `AI_PROVIDER_SECONDARY_KEY` (AI-012) |

**A4 variables each provider lacks.** A4 reads `wind_speed`, `wind_gust`, `visibility`, `wave_height`, `current_speed` and `sea_level` (`part1/feasibility/model.py`).
- **Open-Meteo:** none are missing. All six were present at every step of the recorded answers. Sea level is NULL until the MSL-above-LAT offset exists (DEC-26). Past day 8, the marine fields are NULL.
- **Stormglass:** none are missing according to the documentation. This is not yet confirmed on a recorded answer, because no key was available on 2026-12-06.
- **Not in `environment_forecast_points`:** current direction. The adapters return it as `current_direction_deg` (from, degrees true), but `point_rows()` leaves it out (AI-020 task decision).

**Production.** Both free tiers are non-commercial. Each provider needs a paid plan before production (DEC-26 follow-up), and the port server needs outbound internet (AIBD-031).

## Rules (DEC-26)

- **Gaps, never defaults.** A variable missing from an answer is NULL and a `NOT_SUPPLIED` gap. A step without a value is NULL and counted in a `MISSING_VALUES` gap.
- **Units through `common.units` (AI-014).** Each provider's unit texts map to PortSync units. An unknown unit is an error. Speeds and visibility keep the provider's unit, which is recorded in the run's unit columns. A value is converted only when one variable of a group (for example gusts) comes in a different unit from the run's. Converted values are rounded to their column's scale.
- **Directions.** Degrees true, the direction the flow comes from, in [0, 360).
- **Sea level.** The provider's MSL value plus `msl_above_lat_m`, the Z0 offset from AI-021 (`data/tide/`), passed in by the caller. Without the offset, sea level is NULL and a `NO_DATUM_OFFSET` gap.
- **Times.** Aware UTC. Open-Meteo is asked for GMT, and an answer with another offset is rejected.

## Files

- `result.py`: `ForecastResult`, `ForecastPoint`, `Gap`, `Location`, `assemble`, `load_payload` (numbers read as `Decimal`).
- `values.py`: number checks, unit tables, direction and datum conversion, `convert_columns`, `http_get` (HTTPS, 30 s timeout, no retry).
- `open_meteo.py`, `stormglass.py`: `request_urls` / `request`, `fetch`, `parse`.
- Fixtures in `tests/fixtures/providers/`:
  - **Recorded** Open-Meteo answers for Damietta: port point 31.46, 31.76, served from the grid cell at 31.4618, 31.7927; wave point 31.53, 31.76, served from the cell at 31.5417, 31.7917. The URLs and the retrieval time are in `RECORDED_2026-12-06.json`.
  - **SYNTHETIC** Stormglass answers (`SYNTHETIC_stormglass_*.json`), hand-made from the documentation.
- `tools/providers/record_payloads.py` re-records both providers. It records Stormglass only when `STORMGLASS_API_KEY` is set, and strips the key from everything it writes.
