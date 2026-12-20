import pytest
from core.kp_cusp_validation import validate_cusp_geometry


def test_cusp_geometry_accepts_equal_twelve_house_arcs():
    cusps = {house: (house - 1) * 30 for house in range(1, 13)}
    result = validate_cusp_geometry(cusps)
    assert result["valid"] is True
    assert result["total_arc_degrees"] == pytest.approx(360.0)


def test_cusp_geometry_rejects_boolean_longitude():
    cusps = {house: (house - 1) * 30 for house in range(1, 13)}
    cusps[4] = True
    with pytest.raises(TypeError):
        validate_cusp_geometry(cusps)
