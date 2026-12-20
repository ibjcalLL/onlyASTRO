import pytest

from core.kala_bala_ledger import FACTORS, PLANETS
from core.kala_bala_pipeline import COMPONENTS, assemble_kala_bala_calculations


def calculation(factor, value=10.0, convention="shared classical convention"):
    component = COMPONENTS[factor]
    return {
        "component": component,
        "convention": convention,
        "planets": {planet: {"virupas": value} for planet in PLANETS},
    }


def test_partial_pipeline_does_not_invent_missing_factor_values():
    result = assemble_kala_bala_calculations({
        "paksha_bala": calculation("paksha_bala", 12.0),
        "hora_bala": calculation("hora_bala", 20.0),
    })
    assert result["status"] == "partial"
    assert result["missing_factors"] == [
        factor for factor in FACTORS if factor not in ("paksha_bala", "hora_bala")
    ]
    assert result["planets"]["Sun"] == {
        "paksha_bala": 12.0, "hora_bala": 20.0
    }
    assert "aggregate" not in result


def test_complete_pipeline_aggregates_exactly_eight_factors():
    calculations = {factor: calculation(factor, 5.0) for factor in FACTORS}
    result = assemble_kala_bala_calculations(calculations)
    assert result["status"] == "complete"
    assert result["missing_factors"] == []
    assert result["aggregate"]["planets"]["Sun"]["total_virupas"] == 40.0


def test_pipeline_rejects_mixed_conventions_and_unknown_factors():
    with pytest.raises(ValueError, match="same convention"):
        assemble_kala_bala_calculations({
            "paksha_bala": calculation("paksha_bala", convention="A"),
            "hora_bala": calculation("hora_bala", convention="B"),
        })
    with pytest.raises(ValueError, match="unsupported"):
        assemble_kala_bala_calculations({"invented_bala": {}})


def test_pipeline_requires_nonempty_mapping():
    with pytest.raises(ValueError, match="at least one"):
        assemble_kala_bala_calculations({})
    with pytest.raises(TypeError):
        assemble_kala_bala_calculations([])


def test_strict_provenance_mode_requires_metadata_for_each_factor():
    calculations = {factor: calculation(factor) for factor in FACTORS}
    with pytest.raises(ValueError, match="missing required provenance"):
        assemble_kala_bala_calculations(calculations, require_provenance=True)

    for factor, item in calculations.items():
        item["formula_id"] = f"formula-{factor}-v1"
        item["source_reference"] = f"reviewed-source-{factor}"
        item["input_provenance"] = f"input-record-{factor}"
    result = assemble_kala_bala_calculations(calculations, require_provenance=True)
    assert result["status"] == "complete"
    assert result["factor_provenance"]["paksha_bala"]["formula_id"] == "formula-paksha_bala-v1"

def test_strict_provenance_mode_rejects_blank_metadata_and_non_boolean_flag():
    calculations = {factor: calculation(factor) for factor in FACTORS}
    for item in calculations.values():
        item.update(formula_id="formula-v1", source_reference="source", input_provenance="inputs")
    calculations["ayana_bala"]["source_reference"] = " "
    with pytest.raises(ValueError, match="source_reference must not be empty"):
        assemble_kala_bala_calculations(calculations, require_provenance=True)
    calculations["ayana_bala"]["source_reference"] = "source"
    with pytest.raises(TypeError, match="boolean"):
        assemble_kala_bala_calculations(calculations, require_provenance="yes")


@pytest.mark.parametrize("value", [0.0, 60.0])
def test_strict_factor_bounds_accepts_inclusive_boundary_values(value):
    calculations = {factor: calculation(factor, value) for factor in FACTORS}
    result = assemble_kala_bala_calculations(calculations, require_factor_bounds=True)
    assert result["status"] == "complete"


@pytest.mark.parametrize("value", [-0.01, 60.01])
def test_strict_factor_bounds_rejects_out_of_range_values(value):
    calculations = {factor: calculation(factor, 10.0) for factor in FACTORS}
    calculations["paksha_bala"]["planets"]["Mars"]["virupas"] = value
    with pytest.raises(ValueError, match="within 0..60"):
        assemble_kala_bala_calculations(calculations, require_factor_bounds=True)


def test_strict_factor_bounds_flag_must_be_boolean():
    calculations = {"paksha_bala": calculation("paksha_bala")}
    with pytest.raises(TypeError, match="require_factor_bounds"):
        assemble_kala_bala_calculations(calculations, require_factor_bounds="yes")


def test_pipeline_strict_factor_bounds_reaches_final_ledger():
    calculations = {factor: calculation(factor, 60.0) for factor in FACTORS}
    result = assemble_kala_bala_calculations(
        calculations, require_factor_bounds=True
    )
    assert result["aggregate"]["planets"]["Sun"]["total_virupas"] == 480.0
    calculations["ayana_bala"]["planets"]["Sun"]["virupas"] = 60.1
    with pytest.raises(ValueError, match="within 0..60"):
        assemble_kala_bala_calculations(
            calculations, require_factor_bounds=True
        )
