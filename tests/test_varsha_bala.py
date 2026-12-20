import pytest

from core.varsha_bala import PLANETS, calculate_varsha_bala


def test_varsha_bala_awards_only_resolved_year_lord():
    result = calculate_varsha_bala("Jupiter", maximum_virupas=30, convention="test tradition")
    assert result["component"] == "Varsha Bala"
    assert result["planets"]["Jupiter"] == {"virupas": 30.0, "rupas": 0.5}
    assert all(result["planets"][p]["virupas"] == 0 for p in PLANETS if p != "Jupiter")


def test_varsha_bala_rejects_invalid_lord_and_strength():
    with pytest.raises(ValueError, match="year_lord"):
        calculate_varsha_bala("Rahu", convention="test")
    with pytest.raises(ValueError, match="positive"):
        calculate_varsha_bala("Sun", maximum_virupas=0, convention="test")
    with pytest.raises(TypeError, match="numeric"):
        calculate_varsha_bala("Sun", maximum_virupas=True, convention="test")
    with pytest.raises(ValueError, match="convention"):
        calculate_varsha_bala("Sun", convention="  ")
