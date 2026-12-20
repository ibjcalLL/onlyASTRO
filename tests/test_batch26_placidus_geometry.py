import pytest
from core.house_systems import placidus_house_cusps


def test_placidus_returns_twelve_finite_normalized_cusps_at_mid_latitude():
    cusps = placidus_house_cusps(2451545.0, 22.5726, 88.3639)
    assert set(cusps) == set(range(1, 13))
    assert all(0.0 <= value < 360.0 for value in cusps.values())
    assert cusps[7] == pytest.approx((cusps[1] + 180.0) % 360.0)
    assert cusps[4] == pytest.approx((cusps[10] + 180.0) % 360.0)
