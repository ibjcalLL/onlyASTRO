from core.kala_bala_ledger import FACTORS, PLANETS
from core.kala_bala_pipeline import COMPONENTS, assemble_kala_bala_calculations


def calculation(factor, value=10.0):
    return {
        "component": COMPONENTS[factor],
        "convention": "explicit test convention",
        "planets": {planet: {"virupas": value} for planet in PLANETS},
    }


def test_missing_ayana_is_not_zero_filled():
    calculations = {factor: calculation(factor) for factor in FACTORS if factor != "ayana_bala"}
    result = assemble_kala_bala_calculations(calculations)
    assert result["status"] == "partial"
    assert result["missing_factors"] == ["ayana_bala"]
    assert "aggregate" not in result


def test_eight_supplied_outputs_are_complete_but_not_claimed_independently_verified():
    result = assemble_kala_bala_calculations({factor: calculation(factor) for factor in FACTORS})
    assert result["status"] == "complete"
    assert result["aggregate"]["planets"]["Sun"]["total_virupas"] == 80.0
    assert "independent_validation" not in result
    assert result["calculation_boundary"].startswith("All eight calculator outputs validated")
