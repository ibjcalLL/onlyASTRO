import pytest
from core.paksha_bala import PLANETS, calculate_paksha_bala


def classes(value=True):
    return {planet: value for planet in PLANETS}


def test_paksha_bala_full_moon_and_new_moon_endpoints():
    full = calculate_paksha_bala(180, classes(), convention="test linear phase")
    new = calculate_paksha_bala(0, classes(), convention="test linear phase")
    assert full["planets"]["Sun"]["virupas"] == 60
    assert new["planets"]["Sun"]["virupas"] == 0


def test_malefic_receives_complementary_strength():
    result = calculate_paksha_bala(90, classes(False), convention="test")
    assert result["planets"]["Mars"]["virupas"] == 30


def test_wraps_elongation_and_rejects_invalid_classification():
    result = calculate_paksha_bala(270, classes(), convention="test")
    assert result["bright_half_strength_virupas"] == 30
    with pytest.raises(ValueError):
        calculate_paksha_bala(10, {"Sun": True}, convention="test")
