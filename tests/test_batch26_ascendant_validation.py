import pytest
from core.astro_engine import ascendant


@pytest.mark.parametrize("latitude", [90, -90, 91, True, float("nan")])
def test_ascendant_rejects_invalid_latitude(latitude):
    with pytest.raises((TypeError, ValueError)):
        ascendant(2451545.0, latitude, 0.0)


def test_ascendant_rejects_invalid_julian_day():
    with pytest.raises((TypeError, ValueError)):
        ascendant(float("nan"), 0.0, 0.0)
