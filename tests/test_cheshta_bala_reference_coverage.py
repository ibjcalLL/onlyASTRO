import pytest

from core.cheshta_bala_contract import PLANETS
from core.cheshta_bala_reference_coverage import (
    REQUIRED_CASES, validate_cheshta_bala_reference_coverage,
)


def profile():
    return {"reference_coverage": [
        {"fixture_id": f"fixture-{i}", "source_reference": f"reference-{i}",
         "independent_source_id": f"source-group-{i % 2}", "case": case,
         "planets": list(PLANETS)}
        for i, case in enumerate(REQUIRED_CASES)
    ]}


def test_complete_coverage_requires_all_cases_and_planets():
    result = validate_cheshta_bala_reference_coverage(profile())
    assert result["status"] == "declared_reference_coverage_complete"
    assert result["independent_source_count"] == 2
    assert result["formula_implemented"] is False


def test_missing_planet_or_case_is_rejected():
    data = profile()
    data["reference_coverage"][0]["planets"].remove("Saturn")
    with pytest.raises(ValueError, match="coverage incomplete"):
        validate_cheshta_bala_reference_coverage(data)
    data = profile()
    data["reference_coverage"] = data["reference_coverage"][:-1]
    with pytest.raises(ValueError, match="coverage incomplete"):
        validate_cheshta_bala_reference_coverage(data)


def test_single_declared_source_is_rejected():
    data = profile()
    for row in data["reference_coverage"]:
        row["independent_source_id"] = "same-source"
    with pytest.raises(ValueError, match="two distinct"):
        validate_cheshta_bala_reference_coverage(data)


def test_duplicate_fixture_and_unsupported_planet_are_rejected():
    data = profile()
    data["reference_coverage"][1]["fixture_id"] = data["reference_coverage"][0]["fixture_id"]
    with pytest.raises(ValueError, match="unique"):
        validate_cheshta_bala_reference_coverage(data)
    data = profile()
    data["reference_coverage"][0]["planets"] = ["Pluto"]
    with pytest.raises(ValueError, match="supported"):
        validate_cheshta_bala_reference_coverage(data)
