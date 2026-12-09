"""Z0 (MSL above the tide datum), read in one place from the provenance file (AI-021 item 6)."""

import json
from decimal import Decimal
from pathlib import Path

import pytest

from common.config import ConfigurationError
from part1.tide.datum_offset import DATA_DIR, read_offset_file


def test_the_committed_damietta_set_gives_z0_on_lat() -> None:
    offset = read_offset_file("EOT20_DAMIETTA_V1", DATA_DIR)
    assert offset is not None
    assert offset.msl_above_datum_m == Decimal("0.243")
    assert offset.datum_reference == "LAT"
    assert offset.version_label == "EOT20_DAMIETTA_V1"


def test_a_set_without_a_file_has_no_offset(tmp_path: Path) -> None:
    assert read_offset_file("OTHER_SET_V1", tmp_path) is None


def test_a_file_without_z0_is_a_configuration_error(tmp_path: Path) -> None:
    (tmp_path / "S_V1.json").write_text(json.dumps({"datum_reference": "LAT"}), encoding="utf-8")
    with pytest.raises(ConfigurationError, match="z0_m"):
        read_offset_file("S_V1", tmp_path)


def test_a_non_numeric_z0_is_a_configuration_error(tmp_path: Path) -> None:
    (tmp_path / "S_V1.json").write_text(
        json.dumps({"datum_reference": "LAT", "z0_m": "abc"}), encoding="utf-8"
    )
    with pytest.raises(ConfigurationError, match="z0_m"):
        read_offset_file("S_V1", tmp_path)


@pytest.mark.parametrize("label", ["../secrets", "a/b", "", "x" * 41, "a b"])
def test_a_label_that_is_not_a_plain_name_is_refused(label: str, tmp_path: Path) -> None:
    with pytest.raises(ConfigurationError, match="version_label"):
        read_offset_file(label, tmp_path)
