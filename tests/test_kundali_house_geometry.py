"""Regression tests for cyclic cusp geometry in both orientations."""
from core.kundali_house_geometry import validate_house_cusps


def test_ascending_house_cusps_form_one_cycle():
    values = [float(i * 30) for i in range(12)]
    result = validate_house_cusps(values)
    assert result["valid"]
    assert result["direction"] == "ascending"
    assert sum(result["gaps_degrees"]) == 360.0


def test_descending_house_cusps_form_one_cycle():
    values = [float((-i * 30) % 360) for i in range(12)]
    result = validate_house_cusps(values)
    assert result["valid"]
    assert result["direction"] == "descending"
    assert sum(result["gaps_degrees"]) == 360.0


def test_mixed_order_and_multiple_wraps_are_rejected():
    values = [float(i * 30) for i in range(12)]
    values[5], values[6] = values[6], values[5]
    result = validate_house_cusps(values)
    assert not result["valid"]
    assert "House cusp cycle must span exactly 360 degrees in one direction." in result["errors"]


def test_duplicate_cusps_are_rejected():
    values = [float(i * 30) for i in range(12)]
    values[11] = values[10]
    result = validate_house_cusps(values)
    assert not result["valid"]
    assert "House cusps must be distinct." in result["errors"]
