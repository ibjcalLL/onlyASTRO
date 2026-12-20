import pytest

from core.kp_cusp_validation import validate_cusp_geometry


def test_validates_wraparound_cusp_arcs():
    cusps = {house: (350 + (house - 1) * 30) % 360 for house in range(1, 13)}
    result = validate_cusp_geometry(cusps)
    assert result["arc_spans_degrees"][1] == 30
    assert result["total_arc_degrees"] == 360


def test_rejects_missing_duplicate_and_nonfinite_cusps():
    cusps = {house: (house - 1) * 30 for house in range(1, 13)}
    del cusps[12]
    with pytest.raises(ValueError):
        validate_cusp_geometry(cusps)
    cusps = {house: (house - 1) * 30 for house in range(1, 13)}
    cusps[12] = cusps[11]
    with pytest.raises(ValueError):
        validate_cusp_geometry(cusps)
    cusps[12] = float("nan")
    with pytest.raises(ValueError):
        validate_cusp_geometry(cusps)


def test_rejects_non_numeric_and_invalid_threshold():
    cusps = {house: (house - 1) * 30 for house in range(1, 13)}
    cusps[1] = True
    with pytest.raises(TypeError):
        validate_cusp_geometry(cusps)
    with pytest.raises(ValueError):
        validate_cusp_geometry({house: (house - 1) * 30 for house in range(1, 13)}, minimum_arc_degrees=0)
