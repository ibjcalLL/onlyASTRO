import pytest

from core.drik_bala_acceptance import evaluate_drik_bala_acceptance
from core.drik_bala_contract import PLANETS


def profile():
    return {"convention_id": "review-profile", "source_reference": "source pending review",
            "aspect_model": "declared", "orb_policy": "declared",
            "benefic_malefic_classification": "declared",
            "weighting_method": "declared", "aggregation_method": "declared",
            "unit": "virupa",
            "reference_fixtures": [
                {"fixture_id": fid, "source_reference": "fixture source pending review",
                 "expected_virupas": {p: 0.0 for p in PLANETS}}
                for fid in ("fixture-a", "fixture-b")]}


def test_acceptance_requires_all_declared_fixtures_to_pass():
    comparisons = {fid: {"fixture_id": fid, "passed": True}
                   for fid in ("fixture-a", "fixture-b")}
    result = evaluate_drik_bala_acceptance(profile(), comparisons)
    assert result["status"] == "reference_checks_passed"
    assert result["accepted_for_expert_review"] is True
    assert result["formula_implemented"] is False


def test_acceptance_reports_failed_fixture():
    comparisons = {"fixture-a": {"fixture_id": "fixture-a", "passed": True},
                   "fixture-b": {"fixture_id": "fixture-b", "passed": False}}
    result = evaluate_drik_bala_acceptance(profile(), comparisons)
    assert result["status"] == "reference_checks_failed"
    assert result["failed_fixture_ids"] == ["fixture-b"]


def test_acceptance_rejects_missing_or_extra_fixture_results():
    with pytest.raises(ValueError, match="exactly"):
        evaluate_drik_bala_acceptance(profile(), {
            "fixture-a": {"fixture_id": "fixture-a", "passed": True}})


def test_acceptance_rejects_malformed_comparison():
    with pytest.raises(ValueError, match="malformed"):
        evaluate_drik_bala_acceptance(profile(), {
            "fixture-a": {"fixture_id": "wrong", "passed": True},
            "fixture-b": {"fixture_id": "fixture-b", "passed": True}})
