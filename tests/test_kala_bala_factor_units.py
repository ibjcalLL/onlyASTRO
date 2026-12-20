import pytest

from core.kala_bala_factor_adapter import extract_factor_virupas


def result(rupas):
    return {
        "component": "Hora Bala",
        "convention": "test convention",
        "planets": {
            planet: {"virupas": 30.0, "rupas": rupas}
            for planet in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
        },
    }


def test_adapter_accepts_consistent_optional_rupas():
    extracted = extract_factor_virupas(
        result(0.5), expected_component="Hora Bala", factor_name="hora_bala"
    )
    assert extracted["values"]["Sun"] == 30.0


def test_adapter_rejects_inconsistent_rupas():
    with pytest.raises(ValueError, match="rupas must equal"):
        extract_factor_virupas(
            result(1.0), expected_component="Hora Bala", factor_name="hora_bala"
        )


def test_adapter_rejects_nonfinite_or_boolean_rupas():
    for invalid in (float("nan"), float("inf"), True, -0.1):
        with pytest.raises((TypeError, ValueError)):
            extract_factor_virupas(
                result(invalid), expected_component="Hora Bala", factor_name="hora_bala"
            )
