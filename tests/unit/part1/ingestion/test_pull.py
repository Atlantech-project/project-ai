"""A1 provider fallback (AI-040): PRIMARY, then SECONDARY, alerts, and what counts as a failure."""

import urllib.error
from datetime import timedelta
from decimal import Decimal

import pytest

from part1.ingestion.providers import ProviderNotConfigured, Window
from part1.ingestion.pull import error_code, invalid_values, pull_with_fallback
from part1.providers.result import ProviderPayloadError, ProviderRank
from tests.unit.part1.ingestion.stubs import (
    NOW,
    StubProvider,
    capture,
    events,
    failing,
    hourly_result,
    primary,
    secondary,
)

REQUIRED = Window(NOW, NOW + timedelta(hours=72))
EXTENT = Window(NOW, NOW + timedelta(hours=120))


def test_the_primary_answers_and_the_secondary_is_not_asked() -> None:
    first, second = primary(wind_speed=Decimal("10.5")), secondary()
    outcome = pull_with_fallback([first, second], EXTENT, REQUIRED, pull_type="SCHEDULED")
    assert outcome.result is not None
    assert outcome.result.provider_rank is ProviderRank.PRIMARY
    assert outcome.failures == ()
    assert first.calls == [EXTENT] and second.calls == []


def test_a_failed_primary_falls_back_to_the_secondary(caplog: pytest.LogCaptureFixture) -> None:
    capture(caplog)
    first = failing("OPEN_METEO", ProviderRank.PRIMARY, TimeoutError())
    outcome = pull_with_fallback([first, secondary()], EXTENT, REQUIRED, pull_type="SCHEDULED")
    assert outcome.result is not None
    assert outcome.result.provider_rank is ProviderRank.SECONDARY
    assert [(f.source, f.code) for f in outcome.failures] == [("OPEN_METEO", "TIMEOUT")]


def test_a_primary_failure_is_logged_as_an_alert(caplog: pytest.LogCaptureFixture) -> None:
    capture(caplog)
    first = failing("OPEN_METEO", ProviderRank.PRIMARY, ProviderPayloadError("bad"))
    pull_with_fallback(
        [first, secondary()],
        EXTENT,
        REQUIRED,
        pull_type="SCHEDULED",
        log_fields={"berthing_request_id": None},
    )
    alert = next(e for e in events(caplog) if e["event"] == "forecast_provider_failed")
    assert alert["alert"] is True
    assert alert["provider"] == "OPEN_METEO"
    assert alert["provider_rank"] == "PRIMARY"
    assert alert["error_code"] == "INVALID_PAYLOAD"
    assert alert["pull_type"] == "SCHEDULED"
    assert alert["level"] == 30  # WARNING
    assert "bad" not in str(alert)  # no exception text: it can hold a URL or a key


def test_both_failing_returns_no_result_and_logs_an_error(
    caplog: pytest.LogCaptureFixture,
) -> None:
    capture(caplog)
    first = failing("OPEN_METEO", ProviderRank.PRIMARY, OSError())
    second = failing("STORMGLASS", ProviderRank.SECONDARY, ProviderNotConfigured("no key"))
    outcome = pull_with_fallback([first, second], EXTENT, REQUIRED, pull_type="SCHEDULED")
    assert outcome.result is None
    assert [f.code for f in outcome.failures] == ["NETWORK_ERROR", "NOT_CONFIGURED"]
    logged = events(caplog)
    assert [e["provider"] for e in logged if e["event"] == "forecast_provider_failed"] == [
        "OPEN_METEO",
        "STORMGLASS",
    ]
    final = next(e for e in logged if e["event"] == "forecast_pull_failed")
    assert final["level"] == 40  # ERROR
    assert final["providers"] == ["OPEN_METEO", "STORMGLASS"]


def test_an_answer_short_of_the_required_horizon_is_a_failure() -> None:
    def short(window: Window) -> object:
        return hourly_result("OPEN_METEO", ProviderRank.PRIMARY, window.start, 24)

    first = StubProvider("OPEN_METEO", ProviderRank.PRIMARY, answer=short)  # type: ignore[arg-type]
    outcome = pull_with_fallback([first, secondary()], EXTENT, REQUIRED, pull_type="SCHEDULED")
    assert outcome.failures[0].code == "INSUFFICIENT_HORIZON"
    assert outcome.result is not None and outcome.result.source == "STORMGLASS"


def test_an_answer_starting_after_the_required_start_is_a_failure() -> None:
    def late(window: Window) -> object:
        return hourly_result("OPEN_METEO", ProviderRank.PRIMARY, NOW + timedelta(hours=3), 200)

    first = StubProvider("OPEN_METEO", ProviderRank.PRIMARY, answer=late)  # type: ignore[arg-type]
    outcome = pull_with_fallback([first], EXTENT, REQUIRED, pull_type="SCHEDULED")
    assert outcome.result is None
    assert outcome.failures[0].code == "INSUFFICIENT_HORIZON"


def test_values_the_table_would_refuse_are_a_failure() -> None:
    first = primary(current_speed=Decimal("-0.10"))  # chk_efp_values: current_speed >= 0
    outcome = pull_with_fallback([first, secondary()], EXTENT, REQUIRED, pull_type="SCHEDULED")
    assert outcome.failures[0].code == "INVALID_VALUES"
    assert outcome.result is not None and outcome.result.source == "STORMGLASS"


@pytest.mark.parametrize(
    ("values", "bad"),
    [
        ({"wind_speed": Decimal("-1")}, "wind_speed"),
        ({"wave_period": Decimal("-0.5")}, "wave_period"),
        ({"wave_height": Decimal("100.00")}, "wave_height"),  # decimal(4,2)
        ({"sea_level": Decimal("100.000")}, "sea_level"),  # decimal(5,3)
        ({"wind_direction_deg": Decimal("360")}, "wind_direction_deg"),
    ],
)
def test_invalid_values_names_the_field(values: dict[str, Decimal], bad: str) -> None:
    result = hourly_result("OPEN_METEO", ProviderRank.PRIMARY, NOW, 2, **values)
    assert invalid_values(result) == [bad]


def test_negative_sea_level_is_allowed() -> None:
    # sea_level has no CHECK: below the datum is a real (if rare) value.
    result = hourly_result("OPEN_METEO", ProviderRank.PRIMARY, NOW, 2, sea_level=Decimal("-0.1"))
    assert invalid_values(result) == []


@pytest.mark.parametrize(
    ("error", "code"),
    [
        (urllib.error.HTTPError("https://x", 429, "Too Many", {}, None), "HTTP_429"),  # type: ignore[arg-type]
        (urllib.error.URLError("down"), "NETWORK_ERROR"),
        (TimeoutError(), "TIMEOUT"),
        (TimeoutError(), "TIMEOUT"),
        (ConnectionResetError(), "NETWORK_ERROR"),
        (ProviderPayloadError("x"), "INVALID_PAYLOAD"),
        (ProviderNotConfigured("x"), "NOT_CONFIGURED"),
        (ValueError("x"), "INTERNAL_ERROR"),
    ],
)
def test_error_codes(error: Exception, code: str) -> None:
    assert error_code(error) == code


def test_the_providers_are_tried_in_rank_order_whatever_the_list_order() -> None:
    first, second = primary(), secondary()
    outcome = pull_with_fallback([second, first], EXTENT, REQUIRED, pull_type="SCHEDULED")
    assert outcome.result is not None and outcome.result.source == "OPEN_METEO"
    assert second.calls == []


def test_no_provider_at_all_is_a_configuration_error() -> None:
    from common.config import ConfigurationError

    with pytest.raises(ConfigurationError, match="no weather provider"):
        pull_with_fallback([], EXTENT, REQUIRED, pull_type="SCHEDULED")
