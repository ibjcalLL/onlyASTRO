import pytest
from core.kala_bala_ledger import FACTORS, PLANETS, aggregate_kala_bala


def _values(value=60):
    return {planet: {factor: value for factor in FACTORS} for planet in PLANETS}


def test_strict_factor_bounds_accepts_sixty_and_rejects_above_sixty():
    result = aggregate_kala_bala(_values(60), convention="test", require_factor_bounds=True)
    assert result["planets"]["Sun"]["total_virupas"] == 480
    values = _values(60)
    values["Mars"][FACTORS[0]] = 60.01
    with pytest.raises(ValueError):
        aggregate_kala_bala(values, convention="test", require_factor_bounds=True)
