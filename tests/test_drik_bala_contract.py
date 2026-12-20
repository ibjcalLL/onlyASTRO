import pytest
from core.drik_bala_contract import PLANETS, validate_drik_bala_profile, compare_drik_bala_reference_result

def make_profile():
    vals = {p: (-12.5 if p == "Mars" else 18.0) for p in PLANETS}
    return {"convention_id":"test-drik-convention","source_reference":"declared-primary-source","aspect_model":"declared graha drishti model","orb_policy":"declared orb handling","benefic_malefic_classification":"declared classification table","weighting_method":"declared strength weighting","aggregation_method":"signed benefic minus malefic sum","unit":"virupa","reference_fixtures":[{"fixture_id":"a","source_reference":"source-a","expected_virupas":vals},{"fixture_id":"b","source_reference":"source-b","expected_virupas":vals}]}

def test_profile_accepts_signed_reference_values():
    assert validate_drik_bala_profile(make_profile())["status"] == "evidence_profile_valid"

def test_profile_requires_explicit_aspect_and_weighting_rules():
    data = make_profile()
    del data["orb_policy"]
    with pytest.raises(ValueError, match="orb_policy"):
        validate_drik_bala_profile(data)

def test_reference_comparison_accepts_negative_drik_values():
    vals = {p: (-12.5 if p == "Mars" else 18.0) for p in PLANETS}
    result = compare_drik_bala_reference_result(make_profile(), "a", vals)
    assert result["passed"] is True
    assert result["comparisons"]["Mars"]["calculated_virupas"] == -12.5

def test_reference_comparison_rejects_incomplete_planet_set():
    vals = {p: 1.0 for p in PLANETS}
    vals.pop("Saturn")
    with pytest.raises(ValueError, match="exactly seven"):
        compare_drik_bala_reference_result(make_profile(), "a", vals)
