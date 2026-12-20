import pytest

from core.kala_bala_factor_adapter import extract_factor_virupas
from core.kala_bala_pipeline import assemble_kala_bala_calculations
from core.kala_bala_ledger import PLANETS


def calculation(**metadata):
    return {
        "component": "Hora Bala",
        "convention": "named test convention",
        "planets": {planet: {"virupas": 12.0} for planet in PLANETS},
        **metadata,
    }


def test_adapter_preserves_optional_formula_provenance():
    result = extract_factor_virupas(
        calculation(formula_id="hora-classical-v1", source_reference="Text X, chapter 2"),
        expected_component="Hora Bala", factor_name="hora_bala",
    )
    assert result["formula_id"] == "hora-classical-v1"
    assert result["source_reference"] == "Text X, chapter 2"


def test_adapter_rejects_empty_or_non_string_provenance():
    for metadata in ({"formula_id": ""}, {"source_reference": 12}, {"input_provenance": []}):
        with pytest.raises((TypeError, ValueError)):
            extract_factor_virupas(
                calculation(**metadata), expected_component="Hora Bala", factor_name="hora_bala"
            )


def test_pipeline_reports_factor_provenance_and_unknowns():
    result = assemble_kala_bala_calculations({
        "hora_bala": calculation(formula_id="hora-v1", source_reference="Verified source pending"),
    })
    assert result["factor_provenance"]["hora_bala"]["formula_id"] == "hora-v1"
    assert result["factor_provenance"]["hora_bala"]["source_reference"] == "Verified source pending"
    assert result["factor_provenance"]["hora_bala"]["input_provenance"] is None
