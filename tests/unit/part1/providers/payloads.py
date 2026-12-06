"""Load the provider payload fixtures (AI-020) the way the adapters read an answer."""

from pathlib import Path
from typing import Any, Final

from part1.providers.result import load_payload

FIXTURES: Final = Path(__file__).resolve().parents[3] / "fixtures" / "providers"


def load(name: str) -> dict[str, Any]:
    return load_payload((FIXTURES / name).read_bytes())
