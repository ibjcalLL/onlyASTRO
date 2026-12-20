import pytest

from core.cheshta_bala_contract import (
    PLANETS, validate_cheshta_bala_formula_profile,
    compare_cheshta_bala_reference_result,
)


def profile():
    values = {planet: 30.0 for planet in PLANETS}
    return {
        "convention_id": "test-convention",
        "source_reference": "independent-test-source",
        "motion_definition": "geocentric longitudinal motion",
        "time_scale_definition": "declared time scale",
        "normalization_definition": "declared 0..60 virupa mapping",
        "retrograde_rule": "explicitly declared retrograde treatment",
        "sun_moon_rule": "explicitly declared Sun and Moon treatment",
        "unit": "virupa",
        "reference_fixtures": [
            {"fixture_id": "fixture-a", "source_reference": "source-a", "expected_virupas": values},
            {"fixture_id": "fixture-b", "source_reference": "source-b", "expected_virupas": values},
        ],
    }


def test_profile_requires_motion_and_special_planet_rules():
    data = profile()
    del data["retrograde_rule"]
    with pytest.raises(ValueError, match="retrograde_rule"):
        validate_cheshta_bala_formula_profile(data)


def test_profile_validates_but_does_not_claim_formula_implementation():
    result = validate_cheshta_bala_formula_profile(profile())
    assert result["status"] == "evidence_profile_valid"
    assert result["formula_implemented"] is False


def test_reference_comparison_passes_exact_fixture():
    values = {planet: 30.0 for planet in PLANETS}
    result = compare_cheshta_bala_reference_result(profile(), "fixture-a", values)
    assert result["passed"] is True


def test_reference_comparison_rejects_missing_planet():
    values = {planet: 30.0 for planet in PLANETS}
    values.pop("Saturn")
    with pytest.raises(ValueError, match="exactly seven"):
        compare_cheshta_bala_reference_result(profile(), "fixture-a", values)


def test_reference_comparison_rejects_unknown_fixture():
    with pytest.raises(ValueError, match="unknown fixture"):
        compare_cheshta_bala_reference_result(profile(), "missing", {p: 30 for p in PLANETS})
