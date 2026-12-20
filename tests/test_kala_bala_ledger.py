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


@pytest.mark.parametrize("value", [0.0, 60.0])
def test_strict_factor_bounds_accepts_inclusive_limits(value):
    values = sample()
    values["Sun"][FACTORS[0]] = value
    result = aggregate_kala_bala(values, convention="test", require_factor_bounds=True)
    assert result["planets"]["Sun"]["factors_virupas"][FACTORS[0]] == value


@pytest.mark.parametrize("value", [60.0001, 75.0])
def test_strict_factor_bounds_rejects_values_above_sixty(value):
    values = sample()
    values["Saturn"][FACTORS[-1]] = value
    with pytest.raises(ValueError, match="within 0..60"):
        aggregate_kala_bala(values, convention="test", require_factor_bounds=True)


def test_strict_factor_bounds_flag_must_be_boolean():
    with pytest.raises(TypeError, match="require_factor_bounds"):
        aggregate_kala_bala(sample(), convention="test", require_factor_bounds="yes")
