import pytest
from core.jaimini_engine import argala_from_sign


def test_argala_reports_intervention_and_obstruction_occupancy():
    positions = {"Sun": 30.0, "Moon": 90.0, "Mars": 300.0}
    rows = argala_from_sign(positions, 0)
    assert len(rows) == 4
    assert rows[0]["argala_sign"] == "Taurus"
    assert rows[0]["argala_planets"] == ["Sun"]
    assert rows[0]["obstruction_sign"] == "Aquarius"
    assert rows[0]["obstruction_planets"] == ["Mars"]
    assert rows[0]["net_count"] == 0


def test_argala_rejects_invalid_target_and_non_mapping_positions():
    with pytest.raises(TypeError):
        argala_from_sign([], 0)
    with pytest.raises(ValueError):
        argala_from_sign({}, 12)
