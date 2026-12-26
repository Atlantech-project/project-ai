"""The six squat thresholds from `port_settings` (AI-045; keys Proposed in CT-18)."""

from decimal import Decimal

import pytest

from common.config import ConfigurationError, PortSettings
from part1.ukc import SQUAT_SETTING_KEYS, squat_thresholds
from tests.unit.part1.ukc.builders import THRESHOLDS

PROPOSED = dict(zip(SQUAT_SETTING_KEYS, ["1.1", "1.4", "0.10", "0.25", "0.5", "0.85"], strict=True))


def settings(**overrides: str | None) -> PortSettings:
    values = {**PROPOSED, **overrides}
    return PortSettings([(k, v, "DECIMAL") for k, v in values.items() if v is not None])


def test_the_six_keys_are_read() -> None:
    assert squat_thresholds(settings()) == THRESHOLDS


@pytest.mark.parametrize("key", SQUAT_SETTING_KEYS)
def test_a_missing_key_is_a_configuration_error(key: str) -> None:
    with pytest.raises(ConfigurationError, match=key):
        squat_thresholds(settings(**{key: None}))


def test_a_key_of_another_type_is_a_configuration_error() -> None:
    rows = [(k, v, "DECIMAL") for k, v in PROPOSED.items()]
    rows[0] = (rows[0][0], "1", "INT")
    with pytest.raises(ConfigurationError, match=SQUAT_SETTING_KEYS[0]):
        squat_thresholds(PortSettings(rows))


def test_values_out_of_order_are_a_configuration_error() -> None:
    with pytest.raises(ConfigurationError, match="Cb bounds"):
        squat_thresholds(settings(ukc_squat_cb_min="0.9"))


def test_values_are_not_rounded() -> None:
    assert squat_thresholds(settings(ukc_squat_max_blockage="0.255")).max_blockage == Decimal(
        "0.255"
    )
