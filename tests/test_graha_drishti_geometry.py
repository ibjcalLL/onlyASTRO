import pytest

from core.graha_drishti_geometry import calculate_graha_drishti_geometry, PLANETS


def chart(**overrides):
    values = {planet: index * 30.0 for index, planet in enumerate(PLANETS)}
    values.update(overrides)
    return values


def test_all_classical_planets_have_seventh_aspect_geometry():
    result = calculate_graha_drishti_geometry(chart())
    rows = [row for row in result["aspects"] if row["target_angle_degrees"] == 180.0]
    assert len(rows) == 7 * 6
    assert all(row["aspecting_planet"] != row["aspected_planet"] for row in rows)


def test_mars_jupiter_saturn_special_aspect_angles_are_present():
    result = calculate_graha_drishti_geometry(chart())
    rows = result["aspects"]
    for planet, expected in {
        "Mars": {90.0, 180.0, 270.0},
        "Jupiter": {120.0, 180.0, 240.0},
        "Saturn": {60.0, 180.0, 300.0},
    }.items():
        actual = {r["target_angle_degrees"] for r in rows if r["aspecting_planet"] == planet}
        assert actual == expected


def test_exact_aspect_boundary_is_detected():
    values = chart(Sun=0.0, Moon=180.0)
    result = calculate_graha_drishti_geometry(values)
    row = next(r for r in result["aspects"] if r["aspecting_planet"] == "Sun" and r["aspected_planet"] == "Moon")
    assert row["is_exact"]
    assert row["angular_deviation_degrees"] == 0.0


def test_longitudes_wrap_at_360_degrees():
    values = chart(Sun=350.0, Moon=170.0)
    result = calculate_graha_drishti_geometry(values)
    row = next(r for r in result["aspects"] if r["aspecting_planet"] == "Sun" and r["aspected_planet"] == "Moon")
    assert row["directed_separation_degrees"] == 180.0


def test_invalid_planet_set_and_nonfinite_longitudes_are_rejected():
    values = chart()
    values.pop("Saturn")
    with pytest.raises(ValueError):
        calculate_graha_drishti_geometry(values)
    values = chart(Sun=float("nan"))
    with pytest.raises(ValueError):
        calculate_graha_drishti_geometry(values)
