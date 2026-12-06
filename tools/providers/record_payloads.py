"""Record provider answers for Damietta as test fixtures (AI-020).

    uv run python -m tools.providers.record_payloads tests/fixtures/providers --label 2026-12-06

Open-Meteo needs no key. Stormglass is recorded only when `STORMGLASS_API_KEY` is set in the
environment; the key is sent in a header, and any copy of it in an answer is replaced by
`<redacted>` before the file is written. A `RECORDED_<label>.json` manifest lists each file with
its request URL (which never holds a key) and the retrieval time.
"""

import argparse
import json
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Final

from part1.providers import open_meteo, stormglass
from part1.providers.result import Location
from part1.providers.values import HttpGet, http_get

# DEC-21: the Damietta port point and the offshore wave point.
PORT: Final = Location(latitude=Decimal("31.46"), longitude=Decimal("31.76"))
WAVE_POINT: Final = Location(latitude=Decimal("31.53"), longitude=Decimal("31.76"))
FORECAST_DAYS: Final = 7
KEY_VARIABLE: Final = "STORMGLASS_API_KEY"
REDACTED: Final = b"<redacted>"


def strip_key(raw: bytes, key: str | None) -> bytes:
    """`raw` with every copy of `key` replaced; unchanged without a key."""
    if not key:
        return raw
    return raw.replace(key.encode("utf-8"), REDACTED)


def record(
    out: Path,
    label: str,
    env: Mapping[str, str],
    get: HttpGet = http_get,
    now: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> list[Path]:
    """Fetch and write the answers; return the files written (manifest last)."""
    key = env.get(KEY_VARIABLE, "").strip() or None
    requests: list[tuple[str, str, Mapping[str, str]]] = []
    forecast_url, marine_url = open_meteo.request_urls(PORT, WAVE_POINT, FORECAST_DAYS)
    requests += [
        (f"openmeteo_forecast_damietta_{label}.json", forecast_url, {}),
        (f"openmeteo_marine_damietta_{label}.json", marine_url, {}),
    ]
    if key is not None:
        start = now().replace(minute=0, second=0, microsecond=0)
        end = start + timedelta(days=FORECAST_DAYS)
        for name, at, params in (
            ("weather", PORT, stormglass.WEATHER_PARAMS),
            ("marine", WAVE_POINT, stormglass.MARINE_PARAMS),
        ):
            sg_url, sg_headers = stormglass.request(at, params, start, end, key)
            requests.append((f"stormglass_{name}_damietta_{label}.json", sg_url, sg_headers))
    out.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    manifest = []
    for filename, url, headers in requests:
        body = strip_key(get(url, headers), key)
        path = out / filename
        path.write_bytes(body)
        written.append(path)
        manifest.append(
            {"file": filename, "url": url, "retrieved_at": now().isoformat(timespec="seconds")}
        )
    path = out / f"RECORDED_{label}.json"
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return [*written, path]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("out", type=Path)
    parser.add_argument("--label", required=True, help="file name label, e.g. the date")
    args = parser.parse_args(argv)
    for path in record(args.out, args.label, os.environ):
        print(path)
    if not os.environ.get(KEY_VARIABLE, "").strip():
        print(f"{KEY_VARIABLE} not set: Stormglass not recorded", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
