import pytest

from core.kp_engine import calculate_kp_layer, _house_from_cusps


POSITIONS = {
    "Sun": 12.0, "Moon": 42.0, "Mercury": 72.0, "Venus": 102.0,
    "Mars": 132.0, "Jupiter": 162.0, "Saturn": 192.0,
}


def test_kp_equal_house_remains_backward_compatible():
    result = calculate_kp_layer(POSITIONS, 0.0, 2451545.0)
    assert result["house_system"] == "equal"
    assert result["cusp_lords"][0]["longitude"] == 0.0
    assert result["method"].endswith("equal-house cusps.")


def test_kp_placidus_requires_complete_location_and_ayanamsa_inputs():
    with pytest.raises(ValueError, match="require julian_day"):
        calculate_kp_layer(POSITIONS, 0.0, 2451545.0, house_system="placidus")


def test_kp_placidus_integrates_real_cusps_and_house_occupancy():
    result = calculate_kp_layer(
        POSITIONS, 0.0, 2451545.0, house_system="placidus",
        latitude=22.5726, longitude=88.3639, ayanamsa_degrees=23.8,
    )
    assert result["house_system"] == "placidus"
    assert len(result["cusp_lords"]) == 12
    assert result["method"].endswith("Placidus cusps converted from tropical to sidereal.")
    assert all(0.0 <= row["longitude"] < 360.0 for row in result["cusp_lords"])
    assert all(1 <= row["occupied_house"] <= 12 for row in result["significators"].values())


def test_house_from_cusps_assigns_exact_boundary_to_starting_house():
    cusps = {1: 10.0, 2: 40.0, 3: 70.0, 4: 100.0, 5: 130.0, 6: 160.0,
             7: 190.0, 8: 220.0, 9: 250.0, 10: 280.0, 11: 310.0, 12: 340.0}
    assert _house_from_cusps(10.0, cusps) == 1
    assert _house_from_cusps(40.0, cusps) == 2
    assert _house_from_cusps(359.0, cusps) == 12


def test_kp_rejects_unknown_house_system():
    with pytest.raises(ValueError, match="house_system"):
        calculate_kp_layer(POSITIONS, 0.0, house_system="koch")
