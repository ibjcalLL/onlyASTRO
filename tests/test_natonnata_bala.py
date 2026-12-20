import pytest
from core.natonnata_bala import calculate_natonnata_bala


def test_natonnata_noon_midnight_and_mercury_neutrality():
    noon = calculate_natonnata_bala(12, convention="test diurnal")
    midnight = calculate_natonnata_bala(0, convention="test diurnal")
    assert noon["planets"]["Sun"]["virupas"] == 60
    assert noon["planets"]["Moon"]["virupas"] == 0
    assert midnight["planets"]["Sun"]["virupas"] == 0
    assert midnight["planets"]["Moon"]["virupas"] == 60
    assert noon["planets"]["Mercury"]["virupas"] == 30


def test_natonnata_rejects_civil_hour_outside_day():
    with pytest.raises(ValueError):
        calculate_natonnata_bala(24, convention="test")
