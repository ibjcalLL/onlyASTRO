from core.ephemeris_validation import angular_difference_degrees, compare_longitude


def test_angular_difference_wraps_across_zero():
    assert angular_difference_degrees(359.9, 0.1) == pytest.approx(0.2)


def test_reference_comparison_uses_shortest_arc():
    case = {"body": "Mars", "julian_day": 2451545.0, "longitude_deg": 0.1, "tolerance_arcsec": 720.0}
    result = compare_longitude(359.9, case)
    assert result["difference_arcsec"] == pytest.approx(720.0)
    assert result["passed"]


import pytest
