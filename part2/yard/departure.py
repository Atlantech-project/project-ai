"""When a container leaves the yard (DEC-29 rule 2), and its overall size (P6)."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Final

from common.config import ConfigurationError, PortSettings
from part2.yard.model import UNKNOWN_DEPARTURE, Departure, DepartureSource, OogSize

# Name approved in AI-065 P7; it has no value yet (DEC-29 G-05, INT-L1).
KEY_IMPORT_DWELL: Final = "yard_import_dwell_hours"

# ISO 668 nominal external dimensions of series 1 freight containers, metres (P6). If the Backend
# adds dimension columns, those win.
ISO_668_LENGTH_M: Final = {
    20: Decimal("6.058"),
    40: Decimal("12.192"),
    45: Decimal("13.716"),
}
ISO_668_WIDTH_M: Final = Decimal("2.438")
ISO_668_HEIGHT_M: Final = Decimal("2.591")
ISO_668_HIGH_CUBE_HEIGHT_M: Final = Decimal("2.896")


def import_dwell(settings: PortSettings) -> timedelta | None:
    """The default import dwell time. None while the key isn't seeded: AI-065 I7 then gives every
    container rule 2 (c), unknown. A row that is there but unusable is a configuration error."""
    if not settings.has(KEY_IMPORT_DWELL):
        return None
    hours = settings.get_int(KEY_IMPORT_DWELL)
    if hours <= 0:
        raise ConfigurationError(f"{KEY_IMPORT_DWELL} must be positive: {hours}")
    return timedelta(hours=hours)


def departure(planned_start: datetime | None, dwell: timedelta | None) -> Departure:
    """Rule 2 (b) from the discharging vessel's planned berth start, else rule 2 (c).

    Rule 2 (a) has no data until G-01, so a transshipment can't be told from an import here.
    """
    if planned_start is None or dwell is None:
        return UNKNOWN_DEPARTURE
    return Departure(planned_start.astimezone(UTC) + dwell, DepartureSource.IMPORT_DWELL)


def oog_size(
    length_ft: int,
    is_high_cube: bool,
    *,
    front_cm: int | None,
    back_cm: int | None,
    right_cm: int | None,
    left_cm: int | None,
    height_cm: int | None,
) -> OogSize | None:
    """Overall size when any overhang is given; None: the container is in gauge."""
    overhangs = (front_cm, back_cm, right_cm, left_cm, height_cm)
    if all(value is None for value in overhangs):
        return None
    front, back, right, left, top = (Decimal(value or 0) / 100 for value in overhangs)
    standard = ISO_668_HIGH_CUBE_HEIGHT_M if is_high_cube else ISO_668_HEIGHT_M
    # A length with no slot (P4) is refused for its length; its size is then never compared.
    return OogSize(
        length=ISO_668_LENGTH_M.get(length_ft, Decimal(0)) + front + back,
        width=ISO_668_WIDTH_M + right + left,
        height=standard + top,
    )
