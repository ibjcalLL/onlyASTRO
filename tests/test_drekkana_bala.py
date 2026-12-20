import pytest

from core.drekkana_bala import calculate_drekkana_bala


def positions_at_degree(degree):
    return {planet: degree for planet in (
        "Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"
    )}


def test_drekkana_bala_awards_points_by_planet_gender():
    result = calculate_drekkana_bala({
        "Sun": 1.0, "Moon": 11.0, "Mars": 21.0, "Mercury": 21.0,
        "Jupiter": 1.0, "Venus": 11.0, "Saturn": 21.0,
    })
    assert result["planets"]["Sun"]["virupas"] == 15.0
    assert result["planets"]["Moon"]["virupas"] == 15.0
    assert result["planets"]["Mercury"]["virupas"] == 15.0
    assert result["planets"]["Mars"]["virupas"] == 0.0
    assert result["planets"]["Venus"]["virupas"] == 15.0


def test_drekkana_bala_uses_ten_degree_boundaries_and_wraps_zodiac():
    result = calculate_drekkana_bala({
        "Sun": 10.0, "Moon": 40.0, "Mars": 350.0, "Mercury": 20.0,
        "Jupiter": 0.0, "Venus": 40.0, "Saturn": 359.999,
    })
    assert result["planets"]["Sun"]["drekkana_index"] == 2
    assert result["planets"]["Moon"]["drekkana_index"] == 2
    assert result["planets"]["Mars"]["drekkana_index"] == 3
    assert result["planets"]["Mercury"]["drekkana_index"] == 3
    assert result["planets"]["Saturn"]["sign_index"] == 11


@pytest.mark.parametrize("bad", [True, "10", float("nan"), float("inf")])
def test_drekkana_bala_rejects_invalid_longitudes(bad):
    values = positions_at_degree(5.0)
    values["Sun"] = bad
    with pytest.raises((TypeError, ValueError)):
        calculate_drekkana_bala(values)


def test_drekkana_bala_rejects_missing_and_extra_planets():
    with pytest.raises(ValueError, match="missing planets"):
        calculate_drekkana_bala({"Sun": 5.0})
    values = positions_at_degree(5.0)
    values["Pluto"] = 12.0
    with pytest.raises(ValueError, match="unsupported planets"):
        calculate_drekkana_bala(values)


def test_drekkana_bala_reports_convention_and_units():
    result = calculate_drekkana_bala(positions_at_degree(5.0))
    assert result["component"] == "Drekkana Bala"
    assert result["status"] == "component_only"
    assert "other textual" in result["convention_note"].casefold()
