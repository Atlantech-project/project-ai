"""A1 on-demand pull (AI-041): the request horizon and the outcome, without a database."""

from datetime import timedelta

import pytest

from common.config import PortSettings
from part1.ingestion.on_demand import (
    ENV_DATA_UNAVAILABLE,
    DataSource,
    EnvironmentData,
    request_window,
)
from tests.unit.part1.ingestion.stubs import NOW


def settings(**values: str) -> PortSettings:
    return PortSettings([(key, value, "INT") for key, value in values.items()])


def test_the_request_horizon_is_the_assessment_horizon_from_now() -> None:
    window = request_window(NOW, settings(part1_assessment_horizon_hours="72"))
    assert (window.start, window.end) == (NOW, NOW + timedelta(hours=72))


def test_the_horizon_is_read_from_the_settings_given() -> None:
    window = request_window(NOW, settings(part1_assessment_horizon_hours="24"))
    assert window.end - window.start == timedelta(hours=24)


def test_a_missing_horizon_setting_is_a_configuration_error() -> None:
    from common.config import ConfigurationError

    with pytest.raises(ConfigurationError, match="part1_assessment_horizon_hours"):
        request_window(NOW, settings())


@pytest.mark.parametrize(
    ("source", "outcome", "warning"),
    [
        (DataSource.FRESH, None, False),
        (DataSource.STORED, None, True),
        (DataSource.UNAVAILABLE, ENV_DATA_UNAVAILABLE, False),
    ],
)
def test_the_outcome_and_the_stale_warning(
    source: DataSource, outcome: str | None, warning: bool
) -> None:
    run_id = None if source is DataSource.UNAVAILABLE else 7
    data = EnvironmentData(source=source, forecast_run_id=run_id, pull_run_id=9, failures=())
    assert data.outcome == outcome
    assert data.stale_warning is warning


def test_the_outcome_name_is_the_contract_value() -> None:
    import json
    from pathlib import Path

    schema = Path(__file__).resolve().parents[4] / "docs/ref/ai-payloads/c06-completion.schema.json"
    assert ENV_DATA_UNAVAILABLE in json.dumps(json.loads(schema.read_text(encoding="utf-8")))


def test_usable_data_needs_a_run_and_unavailable_has_none() -> None:
    with pytest.raises(ValueError, match="forecast run"):
        EnvironmentData(source=DataSource.FRESH, forecast_run_id=None, pull_run_id=9, failures=())
    with pytest.raises(ValueError, match="forecast run"):
        EnvironmentData(
            source=DataSource.UNAVAILABLE, forecast_run_id=3, pull_run_id=9, failures=()
        )
