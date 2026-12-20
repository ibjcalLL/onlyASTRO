import pytest

from core.kala_bala_ledger import FACTORS, PLANETS, aggregate_kala_bala


def sample():
    return {planet: {factor: 6.0 for factor in FACTORS} for planet in PLANETS}


def test_aggregates_eight_factors_and_converts_to_rupas():
    result = aggregate_kala_bala(sample(), convention="declared classical convention")
    assert result["planets"]["Sun"]["total_virupas"] == 48.0
    assert result["planets"]["Sun"]["total_rupas"] == 0.8


def test_rejects_missing_factor():
    values = sample()
    del values["Sun"][FACTORS[0]]
    with pytest.raises(ValueError):
        aggregate_kala_bala(values, convention="test")


def test_rejects_nonfinite_and_boolean_values():
    values = sample()
    values["Moon"][FACTORS[1]] = float("nan")
    with pytest.raises(ValueError):
        aggregate_kala_bala(values, convention="test")
    values = sample()
    values["Moon"][FACTORS[1]] = True
    with pytest.raises(TypeError):
        aggregate_kala_bala(values, convention="test")


def test_requires_explicit_convention():
    with pytest.raises(ValueError):
        aggregate_kala_bala(sample(), convention=" ")
