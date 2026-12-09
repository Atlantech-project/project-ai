"""EOT20 extraction helpers (AI-021): the land-cell fallback, on SYNTHETIC grids."""

import numpy as np
import pytest

from tools.tide.extract_eot20 import nearest_ocean_cell


def test_the_nearest_ocean_cell_skips_land() -> None:
    lats = np.array([31.0, 31.5])
    lons = np.array([31.5, 32.0])
    ocean = np.array([[False, True], [False, False]])  # only (31.0, 32.0) is sea
    cell = nearest_ocean_cell(lats, lons, ocean, latitude=31.46, longitude=31.76)
    assert (cell.latitude, cell.longitude) == (31.0, 32.0)
    assert cell.distance_km == pytest.approx(56.4, abs=1.0)


def test_no_ocean_cell_is_an_error() -> None:
    with pytest.raises(ValueError, match="no ocean cell"):
        nearest_ocean_cell(np.array([1.0]), np.array([1.0]), np.array([[False]]), 1.0, 1.0)
