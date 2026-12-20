import pytest
from core.hora_bala import calculate_hora_bala


def test_hora_bala_awards_resolved_hour_lord():
    result = calculate_hora_bala("Venus", convention="test Chaldean hour")
    assert result["planets"]["Venus"]["virupas"] == 60
    assert result["planets"]["Saturn"]["virupas"] == 0


def test_hora_bala_rejects_non_classical_lord_and_empty_convention():
    with pytest.raises(ValueError):
        calculate_hora_bala("Rahu", convention="test")
    with pytest.raises(ValueError):
        calculate_hora_bala("Sun", convention=" ")
