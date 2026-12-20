import pytest
from core.tribhaga_bala import calculate_tribhaga_bala


def test_tribhaga_awards_only_resolved_third_lord():
    result = calculate_tribhaga_bala("Mercury", convention="declared test sequence")
    assert result["planets"]["Mercury"]["virupas"] == 60
    assert result["planets"]["Sun"]["virupas"] == 0


def test_tribhaga_custom_scale_and_validation():
    result = calculate_tribhaga_bala("Jupiter", maximum_virupas=30, convention="test")
    assert result["planets"]["Jupiter"]["rupas"] == 0.5
    with pytest.raises(ValueError):
        calculate_tribhaga_bala("Rahu", convention="test")
