import pytest

from core.kala_bala_factor_adapter import PLANETS, extract_factor_virupas


def sample():
    return {
        "component": "Paksha Bala",
        "convention": "declared test convention",
        "planets": {planet: {"virupas": 12.5} for planet in PLANETS},
    }


def test_extracts_all_seven_planet_values_and_provenance():
    result = extract_factor_virupas(
        sample(), expected_component="Paksha Bala", factor_name="paksha_bala"
    )
    assert result["factor_name"] == "paksha_bala"
    assert result["convention"] == "declared test convention"
    assert set(result["values"]) == set(PLANETS)
    assert result["values"]["Moon"] == 12.5


def test_rejects_component_mismatch_or_missing_planet():
    with pytest.raises(ValueError, match="component"):
        extract_factor_virupas(
            sample(), expected_component="Hora Bala", factor_name="hora_bala"
        )
    bad = sample()
    del bad["planets"]["Saturn"]
    with pytest.raises(ValueError, match="exactly seven"):
        extract_factor_virupas(
            bad, expected_component="Paksha Bala", factor_name="paksha_bala"
        )


@pytest.mark.parametrize("bad", [True, -1, float("nan"), float("inf"), "12"])
def test_rejects_invalid_virupa_values(bad):
    result = sample()
    result["planets"]["Mars"]["virupas"] = bad
    with pytest.raises((TypeError, ValueError)):
        extract_factor_virupas(
            result, expected_component="Paksha Bala", factor_name="paksha_bala"
        )


def test_requires_named_convention_and_virupas_field():
    result = sample()
    result["convention"] = " "
    with pytest.raises(ValueError, match="convention"):
        extract_factor_virupas(
            result, expected_component="Paksha Bala", factor_name="paksha_bala"
        )
    result = sample()
    del result["planets"]["Sun"]["virupas"]
    with pytest.raises(ValueError, match="virupas"):
        extract_factor_virupas(
            result, expected_component="Paksha Bala", factor_name="paksha_bala"
        )
