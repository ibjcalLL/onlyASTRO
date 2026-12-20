import pytest
from core.jaimini_engine import argala_from_sign


def test_argala_reports_intervention_and_obstruction_occupancy():
    positions = {"Sun": 30.0, "Moon": 90.0, "Mars": 300.0}
    rows = argala_from_sign(positions, 0)
    assert len(rows) == 4
    assert rows[0]["argala_sign"] == "Taurus"
    assert rows[0]["argala_planets"] == ["Sun"]
    # The documented first virodhargala position is the 12th sign (Pisces).
    # Mars at 300° is in Aquarius and therefore does not occupy this position.
    assert rows[0]["obstruction_sign"] == "Pisces"
    assert rows[0]["obstruction_planets"] == []
    assert rows[0]["net_count"] == 1


def test_argala_rejects_invalid_target_and_non_mapping_positions():
    with pytest.raises(TypeError):
        argala_from_sign([], 0)
    with pytest.raises(ValueError):
        argala_from_sign({}, 12)
