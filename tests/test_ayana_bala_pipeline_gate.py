import pytest

from core.kala_bala_ledger import FACTORS, PLANETS
from core.kala_bala_pipeline import COMPONENTS, assemble_kala_bala_calculations


def result_for(factor, convention="one-convention"):
    return {
        "component": COMPONENTS[factor],
        "convention": convention,
        "planets": {planet: {"virupas": 12.0} for planet in PLANETS},
    }


def test_ayana_bala_is_mandatory_for_complete_kala_bala():
    supplied = {factor: result_for(factor) for factor in FACTORS if factor != "ayana_bala"}
    result = assemble_kala_bala_calculations(supplied)
    assert result["status"] == "partial"
    assert result["missing_factors"] == ["ayana_bala"]
    assert "aggregate" not in result


def test_adding_ayana_factor_under_same_convention_unlocks_ledger_only():
    supplied = {factor: result_for(factor) for factor in FACTORS}
    result = assemble_kala_bala_calculations(supplied)
    assert result["status"] == "complete"
    assert result["aggregate"]["planets"]["Sun"]["total_virupas"] == 96.0


def test_ayana_factor_with_different_convention_is_rejected():
    supplied = {factor: result_for(factor) for factor in FACTORS}
    supplied["ayana_bala"] = result_for("ayana_bala", convention="unreviewed-other")
    with pytest.raises(ValueError, match="same convention"):
        assemble_kala_bala_calculations(supplied)
