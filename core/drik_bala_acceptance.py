"""Evidence gate for deciding whether a Drik Bala profile passed its fixtures."""
from core.drik_bala_contract import validate_drik_bala_profile


def evaluate_drik_bala_acceptance(profile, comparison_results):
    """Require every declared fixture to have a passing comparison result.

    This gate checks completeness and numerical outcomes only. It cannot
    independently authenticate source authority or fixture independence.
    """
    validated = validate_drik_bala_profile(profile)
    if not isinstance(comparison_results, dict):
        raise TypeError("comparison_results must be a mapping by fixture_id.")
    fixture_ids = {row["fixture_id"] for row in profile["reference_fixtures"]}
    if set(comparison_results) != fixture_ids:
        raise ValueError("comparison_results must cover exactly the declared fixtures.")
    failures = []
    for fixture_id, result in comparison_results.items():
        if not isinstance(result, dict) or result.get("fixture_id") != fixture_id:
            raise ValueError(f"{fixture_id} comparison result is malformed.")
        if result.get("passed") is not True:
            failures.append(fixture_id)
    return {
        "status": "reference_checks_passed" if not failures else "reference_checks_failed",
        "accepted_for_expert_review": not failures,
        "fixture_count": validated["fixture_count"],
        "failed_fixture_ids": failures,
        "formula_implemented": False,
        "limitations": [
            "Passing numerical fixtures does not establish classical formula correctness.",
            "Source authority and fixture independence require human review.",
            "This gate does not certify production readiness or scientific validity.",
        ],
    }
