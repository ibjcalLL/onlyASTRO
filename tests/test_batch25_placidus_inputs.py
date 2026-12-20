import pytest
from core.house_systems import placidus_house_cusps


@pytest.mark.parametrize("latitude", [90, -90, 91, -91, True, float("inf")])
def test_placidus_rejects_invalid_latitude(latitude):
    with pytest.raises((TypeError, ValueError)):
        placidus_house_cusps(2451545.0, latitude, 0.0)


@pytest.mark.parametrize("longitude", [181, -181, True, float("nan")])
def test_placidus_rejects_invalid_longitude(longitude):
    with pytest.raises((TypeError, ValueError)):
        placidus_house_cusps(2451545.0, 0.0, longitude)
