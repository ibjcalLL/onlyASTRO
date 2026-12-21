"""Multi-fixture orchestration for independent JPL Horizons validation."""
from core.jpl_horizons_validation import (
    compare_horizons_fixture,
    validate_fixture_metadata,
    validate_horizons_coverage,
)


def compare_horizons_fixtures(
    fixtures,
    *,
    calculator=None,
    tolerance_arcsec=60.0,
    required_bodies=None,
    minimum_epochs_per_body=3,
):
    """Compare archived Horizons fixtures and enforce campaign coverage.

    Each fixture must retain the metadata required by
    validate_fixture_metadata. Reference data is never synthesized here.
    """
    if not isinstance(fixtures, (list, tuple)) or not fixtures:
        raise ValueError("fixtures must be a non-empty list or tuple.")
    reports = []
    for fixture in fixtures:
        checked = validate_fixture_metadata(fixture)
        reports.append(compare_horizons_fixture(
            checked, calculator=calculator, tolerance_arcsec=tolerance_arcsec
        ))
    coverage = validate_horizons_coverage(
        reports,
        required_bodies=required_bodies,
        minimum_epochs_per_body=minimum_epochs_per_body,
    )
    return {
        "status": "passed" if all(report["passed"] for report in reports) and coverage["passed"] else "failed",
        "fixture_count": len(reports),
        "body_count": len({report["body"] for report in reports}),
        "coverage": {**coverage, "complete": coverage["passed"]},
        "reports": reports,
        "reference_source": "archived NASA/JPL Horizons API quantity-31 observer fixtures",
        "limitations": [
            "Validation is only as independent and authoritative as the archived fixtures and their provenance.",
            "The default tolerance is an approximate one-arcminute adapter target, not arcsecond precision.",
            "No live Horizons query is performed by this offline runner.",
        ],
    }
