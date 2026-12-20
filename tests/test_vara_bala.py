import pytest
from core.vara_bala import calculate_vara_bala


def test_vara_bala_awards_weekday_lord():
    result = calculate_vara_bala("Sun", convention="test")
    assert result["planets"]["Sun"]["virupas"] == 45
    assert result["planets"]["Moon"]["virupas"] == 0


def test_vara_bala_validates_inputs():
    with pytest.raises(ValueError):
        calculate_vara_bala("Ketu", convention="test")
    with pytest.raises(ValueError):
        calculate_vara_bala("Sun", maximum_virupas=0, convention="test")
