"""The provider-neutral forecast result (AI-020)."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from common.units import Unit
from part1.providers.result import (
    COLUMN_FIELDS,
    VALUE_FIELDS,
    ForecastPoint,
    ForecastResult,
    Gap,
    GapReason,
    ProviderPayloadError,
    ProviderRank,
    assemble,
    load_payload,
)

T0 = datetime(2026, 12, 6, tzinfo=UTC)


def _assemble(
    points: list[ForecastPoint],
    not_supplied: frozenset[str] = frozenset(),
    datum_offset_known: bool = True,
) -> ForecastResult:
    return assemble(
        source="TEST",
        provider_rank=ProviderRank.PRIMARY,
        wind_speed_unit=Unit.KNOTS,
        current_speed_unit=Unit.KNOTS,
        visibility_unit=Unit.NAUTICAL_MILES,
        points=points,
        not_supplied=not_supplied,
        datum_offset_known=datum_offset_known,
    )


def test_the_columns_are_the_environment_forecast_points_columns() -> None:
    assert COLUMN_FIELDS == (
        "wind_speed",
        "wind_gust",
        "wind_direction_deg",
        "visibility",
        "wave_height",
        "wave_period",
        "wave_direction_deg",
        "current_speed",
        "sea_level",
    )
    assert VALUE_FIELDS == (*COLUMN_FIELDS, "current_direction_deg")


def test_no_points_is_an_error() -> None:
    with pytest.raises(ProviderPayloadError, match="no forecast steps"):
        _assemble([])


def test_one_point_has_no_horizon_end() -> None:
    result = _assemble([ForecastPoint(valid_at=T0, wind_speed=Decimal(1))])
    assert result.horizon_start == T0
    assert result.horizon_end is None


def test_points_are_sorted_by_time() -> None:
    later = ForecastPoint(valid_at=T0 + timedelta(hours=1))
    result = _assemble([later, ForecastPoint(valid_at=T0)])
    assert [p.valid_at for p in result.points] == [T0, T0 + timedelta(hours=1)]


def test_a_naive_time_is_an_error() -> None:
    with pytest.raises(ProviderPayloadError, match="UTC"):
        _assemble([ForecastPoint(valid_at=T0.replace(tzinfo=None))])


def test_every_field_without_values_is_a_gap_in_field_order() -> None:
    result = _assemble(
        [ForecastPoint(valid_at=T0, wind_speed=Decimal(1))],
        not_supplied=frozenset({"wave_height"}),
        datum_offset_known=False,
    )
    gaps = result.gaps
    assert gaps[0] == Gap("wind_gust", GapReason.MISSING_VALUES, 1)
    assert Gap("wave_height", GapReason.NOT_SUPPLIED, 1) in gaps
    assert Gap("sea_level", GapReason.NO_DATUM_OFFSET, 1) in gaps
    assert [g.field for g in gaps] == [f for f in VALUE_FIELDS if f != "wind_speed"]


def test_load_payload_reads_numbers_as_decimals() -> None:
    assert load_payload(b'{"a": 0.1, "b": 2}') == {"a": Decimal("0.1"), "b": 2}


@pytest.mark.parametrize("text", [b'{"a": NaN}', b'{"a": Infinity}', b"[1]", b"not json"])
def test_load_payload_rejects_what_is_not_a_json_object_of_finite_numbers(text: bytes) -> None:
    with pytest.raises(ProviderPayloadError):
        load_payload(text)
