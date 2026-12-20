import pytest

from core.ayana_bala_contract import (
    PLANETS,
    compare_ayana_bala_reference_result,
    validate_ayana_bala_formula_profile,
)


def profile():
    expected = {planet: 10.0 for planet in PLANETS}
    return {
        "convention_id": "reviewed-school-convention-v1",
        "source_reference": "Named source, edition and page to be supplied by reviewer",
        "coordinate_definition": "Declared apparent/geometric and equatorial coordinate rule",
        "epoch_definition": "Declared epoch and time-scale rule",
        "planet_polarity": {planet: "explicit reviewed polarity rule" for planet in PLANETS},
        "scaling_definition": "Explicit reviewed mapping and bounds to virupas",
        "unit": "virupa",
        "reference_fixtures": [
            {"fixture_id": "fixture-a", "source_reference": "Independent source A, page 1", "independent_source_id": "source-a", "expected_virupas": expected},
            {"fixture_id": "fixture-b", "source_reference": "Independent source B, page 2", "independent_source_id": "source-b", "expected_virupas": expected},
        ],
    }


def test_valid_profile_is_evidence_only_not_formula_completion():
    result = validate_ayana_bala_formula_profile(profile())
    assert result["status"] == "evidence_profile_valid"
    assert result["reference_fixture_count"] == 2
    assert "does not implement" in result["calculation_boundary"]


def test_profile_requires_all_planet_polarity_rules_and_two_fixtures():
    data = profile()
    del data["planet_polarity"]["Saturn"]
    with pytest.raises(ValueError, match="exactly seven"):
        validate_ayana_bala_formula_profile(data)
    data = profile()
    data["reference_fixtures"] = data["reference_fixtures"][:1]
    with pytest.raises(ValueError, match="at least two"):
        validate_ayana_bala_formula_profile(data)


def test_profile_rejects_unsourced_or_invalid_reference_values():
    data = profile()
    data["reference_fixtures"][0]["source_reference"] = " "
    with pytest.raises(ValueError, match="source_reference"):
        validate_ayana_bala_formula_profile(data)
    data = profile()
    data["reference_fixtures"][0]["expected_virupas"]["Sun"] = float("nan")
    with pytest.raises(ValueError, match="finite"):
        validate_ayana_bala_formula_profile(data)


def test_reference_comparison_checks_every_planet_and_tolerance():
    data = profile()
    passed = compare_ayana_bala_reference_result(
        data, "fixture-a", {planet: 10.005 for planet in PLANETS}, tolerance=0.01
    )
    assert passed["passed"] is True
    failed_values = {planet: 10.0 for planet in PLANETS}
    failed_values["Mars"] = 10.02
    failed = compare_ayana_bala_reference_result(
        data, "fixture-a", failed_values, tolerance=0.01
    )
    assert failed["passed"] is False
    assert failed["differences_virupas"]["Mars"] == pytest.approx(0.02)


def test_reference_comparison_rejects_unknown_fixture_and_invalid_tolerance():
    data = profile()
    with pytest.raises(ValueError, match="unknown"):
        compare_ayana_bala_reference_result(data, "missing", {p: 1 for p in PLANETS})
    with pytest.raises(ValueError, match="tolerance"):
        compare_ayana_bala_reference_result(data, "fixture-a", {p: 1 for p in PLANETS}, tolerance=-1)



def test_profile_requires_two_distinct_independent_source_ids():
    data = profile()
    data["reference_fixtures"][1]["independent_source_id"] = "source-a"
    with pytest.raises(ValueError, match="two distinct independent_source_id"):
        validate_ayana_bala_formula_profile(data)


def test_profile_rejects_missing_or_blank_independent_source_id():
    data = profile()
    del data["reference_fixtures"][0]["independent_source_id"]
    with pytest.raises(ValueError, match="independent_source_id"):
        validate_ayana_bala_formula_profile(data)
    data = profile()
    data["reference_fixtures"][0]["independent_source_id"] = " "
    with pytest.raises(ValueError, match="independent_source_id"):
        validate_ayana_bala_formula_profile(data)


def test_valid_profile_reports_declared_independent_source_count():
    result = validate_ayana_bala_formula_profile(profile())
    assert result["independent_source_count"] == 2
