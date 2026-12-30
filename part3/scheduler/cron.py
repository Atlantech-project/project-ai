"""The 5-field cron of `part3_evaluation_cron` (CT-18 §4), always in UTC.

Fields: minute, hour, day of month, month, day of week (Sunday is 0 or 7). Each accepts `*`,
numbers, lists, ranges, and steps on `*` or a range. Names and shortcuts such as `@daily` are
refused. As in standard cron, when neither day field starts with `*`, either may match.
"""

import re
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Final

from common.config import ConfigurationError

_PART: Final = re.compile(r"(?:\*|([0-9]{1,2})(?:-([0-9]{1,2}))?)(?:/([0-9]{1,2}))?")
_RANGES: Final = ((0, 59), (0, 23), (1, 31), (1, 12), (0, 7))
_MINUTE: Final = timedelta(minutes=1)


@dataclass(frozen=True)
class Cron:
    minutes: frozenset[int]
    hours: frozenset[int]
    days: frozenset[int]
    months: frozenset[int]
    weekdays: frozenset[int]  # 0 is Sunday
    either_day: bool

    def matches(self, moment: datetime) -> bool:
        utc = moment.astimezone(UTC)
        day = utc.day in self.days
        weekday = utc.isoweekday() % 7 in self.weekdays
        return (
            utc.minute in self.minutes
            and utc.hour in self.hours
            and utc.month in self.months
            and (day or weekday if self.either_day else day and weekday)
        )

    def due(self, after: datetime, now: datetime) -> bool:
        """Whether any minute after `after`, up to and including `now`, matches."""
        minute = after.replace(second=0, microsecond=0) + _MINUTE
        while minute <= now:
            if self.matches(minute):
                return True
            minute += _MINUTE
        return False


def _field(text: str, low: int, high: int) -> frozenset[int]:
    values: set[int] = set()
    for part in text.split(","):
        found = _PART.fullmatch(part)
        if found is None:
            raise ValueError
        first, last, step = found.groups()
        if step is not None and (int(step) == 0 or (first is not None and last is None)):
            raise ValueError
        start = low if first is None else int(first)
        end = high if first is None else int(last or first)
        if not low <= start <= end <= high:
            raise ValueError
        values.update(range(start, end + 1, int(step or 1)))
    return frozenset(values)


def parse_cron(key: str, text: str) -> Cron:
    """Parse the setting `key`; the error names the key and never the value."""
    fields = text.split()
    try:
        minutes, hours, days, months, weekdays = (
            _field(field, low, high) for field, (low, high) in zip(fields, _RANGES, strict=True)
        )
    except ValueError:
        raise ConfigurationError(
            f"port_settings key {key!r} is not a valid 5-field cron", [key]
        ) from None
    return Cron(
        minutes,
        hours,
        days,
        months,
        frozenset(day % 7 for day in weekdays),
        either_day=not fields[2].startswith("*") and not fields[4].startswith("*"),
    )
