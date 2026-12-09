"""Z0, the height of mean sea level above the tide datum, read in one place (AI-021 item 6).

`tide_constituent_sets` has no column for Z0 yet (AI-021 task decision item 6, for the Backend
Team as schema owner). Until it has one, Z0 comes from the provenance file of the active set,
`data/tide/<version_label>.json` (`z0_m`, `datum_reference`). Only this module reads it, so the
switch to a column changes one place. With no active set or no file there is no offset, and
provider sea level stays NULL (DEC-26).
"""

import json
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Final

import sqlalchemy as sa

from common.config import ConfigurationError
from common.db.connection import core_of
from common.db.tables import TIDE_CONSTITUENT_SETS
from common.runtime.runs import Connection

DATA_DIR: Final = Path(__file__).resolve().parents[2] / "data" / "tide"
# `version_label` is varchar(40); only a plain file name may become a path.
_LABEL: Final = re.compile(r"[A-Za-z0-9_.-]{1,40}")


@dataclass(frozen=True)
class ActiveSet:
    id: int
    version_label: str
    datum_reference: str


@dataclass(frozen=True)
class DatumOffset:
    version_label: str
    datum_reference: str  # the datum Z0 is measured above (LAT, DEC-27)
    msl_above_datum_m: Decimal  # Z0


def read_offset_file(version_label: str, data_dir: Path = DATA_DIR) -> DatumOffset | None:
    """Z0 for a set from its provenance file; None when the set has no file."""
    if not _LABEL.fullmatch(version_label) or version_label.strip(".") == "":
        raise ConfigurationError(f"tide set version_label {version_label!r} is not a file name")
    path = data_dir / f"{version_label}.json"
    if not path.is_file():
        return None
    record = json.loads(path.read_text(encoding="utf-8"))
    try:
        z0 = Decimal(str(record["z0_m"]))
        datum = str(record["datum_reference"])
    except KeyError, InvalidOperation:
        raise ConfigurationError(f"{path.name} has no valid z0_m and datum_reference") from None
    if not z0.is_finite():
        raise ConfigurationError(f"{path.name} has no valid z0_m")
    return DatumOffset(version_label, datum, z0)


def read_active_set(connection: Connection) -> ActiveSet | None:
    """The one active `tide_constituent_sets` row (unique `active_key`), or None."""
    row = (
        core_of(connection)
        .execute(
            sa.select(
                TIDE_CONSTITUENT_SETS.c.id,
                TIDE_CONSTITUENT_SETS.c.version_label,
                TIDE_CONSTITUENT_SETS.c.datum_reference,
            ).where(TIDE_CONSTITUENT_SETS.c.is_active == 1)
        )
        .first()
    )
    return None if row is None else ActiveSet(int(row.id), row.version_label, row.datum_reference)


def active_datum_offset(connection: Connection, data_dir: Path = DATA_DIR) -> DatumOffset | None:
    """Z0 of the active set, or None. A file on another datum than the set is an error."""
    active = read_active_set(connection)
    if active is None:
        return None
    offset = read_offset_file(active.version_label, data_dir)
    if offset is not None and offset.datum_reference != active.datum_reference:
        raise ConfigurationError(
            f"{active.version_label}: Z0 is above {offset.datum_reference}, "
            f"the set's datum_reference is {active.datum_reference}"
        )
    return offset
