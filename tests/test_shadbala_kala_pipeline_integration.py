import pytest

import core.shadbala_engine as engine
from core.kala_bala_ledger import FACTORS, PLANETS
from core.kala_bala_pipeline import COMPONENTS


def calculation(factor, value=5.0):
    return {
        "component": COMPONENTS[factor],
        "convention": "integration test convention",
        "planets": {planet: {"virupas": value} for planet in PLANETS},
    }


def test_shadbala_pipeline_rejects_partial_kala_calculations():
    calculations = {factor: calculation(factor) for factor in FACTORS if factor != "ayana_bala"}
    with pytest.raises(ValueError, match="ayana_bala"):
        engine.calculate_shadbala_with_kala_calculations(
            None, None, None, None, calculations, None, None
        )


def test_shadbala_pipeline_passes_complete_factor_values_and_provenance(monkeypatch):
    captured = {}

    def fake_chart(*args, **kwargs):
        captured["args"] = args
        captured["kwargs"] = kwargs
        return {"derived_components": {}, "method_note": "test", "limitations": []}

    monkeypatch.setattr(engine, "calculate_shadbala_with_kala_factors", fake_chart)
    calculations = {factor: calculation(factor) for factor in FACTORS}
    result = engine.calculate_shadbala_with_kala_calculations(
        "positions", "asc", "midpoints", "vargas", calculations,
        "cheshta", "drik", kala_convention="integration test convention",
    )
    assert captured["args"][0:4] == ("positions", "asc", "midpoints", "vargas")
    factor_values = captured["args"][4]
    assert set(factor_values) == set(PLANETS)
    assert factor_values["Sun"] == {factor: 5.0 for factor in FACTORS}
    assert captured["kwargs"]["kala_convention"] == "integration test convention"
    assert result["derived_components"]["kala_bala"]["source"] == "calculator_pipeline"
    assert result["derived_components"]["kala_bala"]["status"] == "complete"


def test_shadbala_integration_can_require_kala_factor_provenance(monkeypatch):
    def fake_chart(*args, **kwargs):
        return {"derived_components": {}, "method_note": "test", "limitations": []}

    monkeypatch.setattr(engine, "calculate_shadbala_with_kala_factors", fake_chart)
    calculations = {factor: calculation(factor) for factor in FACTORS}
    for factor, item in calculations.items():
        item.update(
            formula_id=f"formula-{factor}-v1",
            source_reference=f"reviewed-source-{factor}",
            input_provenance=f"inputs-{factor}",
        )
    result = engine.calculate_shadbala_with_kala_calculations(
        "positions", "asc", "midpoints", "vargas", calculations,
        "cheshta", "drik", require_kala_provenance=True,
    )
    assert result["derived_components"]["kala_bala"]["status"] == "complete"


def test_shadbala_integration_strict_provenance_rejects_missing_metadata(monkeypatch):
    monkeypatch.setattr(
        engine, "calculate_shadbala_with_kala_factors",
        lambda *args, **kwargs: {"derived_components": {}, "method_note": "test", "limitations": []},
    )
    calculations = {factor: calculation(factor) for factor in FACTORS}
    with pytest.raises(ValueError, match="missing required provenance"):
        engine.calculate_shadbala_with_kala_calculations(
            "positions", "asc", "midpoints", "vargas", calculations,
            "cheshta", "drik", require_kala_provenance=True,
        )


def test_shadbala_integration_strict_factor_bounds_rejects_invalid_values(monkeypatch):
    monkeypatch.setattr(
        engine, "calculate_shadbala_with_kala_factors",
        lambda *args, **kwargs: {"derived_components": {}, "method_note": "test", "limitations": []},
    )
    calculations = {factor: calculation(factor, 5.0) for factor in FACTORS}
    calculations["hora_bala"]["planets"]["Jupiter"]["virupas"] = 60.1
    with pytest.raises(ValueError, match="within 0..60"):
        engine.calculate_shadbala_with_kala_calculations(
            "positions", "asc", "midpoints", "vargas", calculations,
            "cheshta", "drik", require_kala_factor_bounds=True,
        )
