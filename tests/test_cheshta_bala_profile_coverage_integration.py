import pytest

from core.cheshta_bala_contract import PLANETS, validate_cheshta_bala_formula_profile


def make_profile():
    return {
        "convention_id": "test-convention", "source_reference": "primary-source",
        "motion_definition": "geocentric longitudinal motion",
        "time_scale_definition": "declared time scale",
        "normalization_definition": "declared 0..60 virupa mapping",
        "retrograde_rule": "explicit rule", "sun_moon_rule": "explicit rule",
        "unit": "virupa",
        "reference_fixtures": [
            {"fixture_id": "a", "source_reference": "ref-a", "expected_virupas": {p: 30 for p in PLANETS}},
            {"fixture_id": "b", "source_reference": "ref-b", "expected_virupas": {p: 31 for p in PLANETS}},
        ],
        "reference_coverage": [
            {"fixture_id": f"coverage-{i}", "source_reference": f"ref-{i}",
             "independent_source_id": f"source-{i % 2}", "case": case,
             "planets": list(PLANETS)}
            for i, case in enumerate(("direct", "stationary", "retrograde", "boundary", "representative"))
        ],
    }


def test_complete_optional_coverage_is_returned_by_profile_validator():
    result = validate_cheshta_bala_formula_profile(make_profile())
    assert result["reference_coverage"]["status"] == "declared_reference_coverage_complete"
    assert result["formula_implemented"] is False


def test_invalid_optional_coverage_blocks_profile_validation():
    data = make_profile()
    data["reference_coverage"] = []
    with pytest.raises(ValueError, match="reference_coverage"):
        validate_cheshta_bala_formula_profile(data)
