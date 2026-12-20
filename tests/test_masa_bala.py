import pytest

from core.masa_bala import PLANETS, calculate_masa_bala


def test_masa_bala_awards_only_resolved_month_lord():
    result = calculate_masa_bala("Venus", maximum_virupas=45, convention="test tradition")
    assert result["component"] == "Masa Bala"
    assert result["planets"]["Venus"] == {"virupas": 45.0, "rupas": 0.75}
    assert all(result["planets"][p]["virupas"] == 0 for p in PLANETS if p != "Venus")


def test_masa_bala_rejects_invalid_lord_and_strength():
    with pytest.raises(ValueError, match="month_lord"):
        calculate_masa_bala("Ketu", convention="test")
    with pytest.raises(ValueError, match="positive"):
        calculate_masa_bala("Moon", maximum_virupas=float("inf"), convention="test")
    with pytest.raises(TypeError, match="numeric"):
        calculate_masa_bala("Moon", maximum_virupas=True, convention="test")
    with pytest.raises(ValueError, match="convention"):
        calculate_masa_bala("Moon", convention="")
