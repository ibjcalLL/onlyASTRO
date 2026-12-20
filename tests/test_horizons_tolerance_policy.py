import pytest

from core.horizons_tolerance_policy import SUPPORTED_BODIES, summarize_horizons_acceptance


def tolerances():
    return {body: {"longitude": 60, "latitude": 60} for body in SUPPORTED_BODIES}


def test_reports_partial_coverage_without_claiming_complete():
    report = {"body": "Mars", "results": [{"longitude_error_arcsec": 12, "latitude_error_arcsec": 8}]}
    result = summarize_horizons_acceptance([report], tolerances_arcsec=tolerances())
    assert result["per_body"]["Mars"]["passed"]
    assert not result["complete_coverage"]
    assert "Sun" in result["missing_bodies"]


def test_detects_per_axis_tolerance_failure():
    report = {"body": "Moon", "results": [{"longitude_error_arcsec": 61, "latitude_error_arcsec": 1}]}
    result = summarize_horizons_acceptance([report], tolerances_arcsec=tolerances())
    assert not result["per_body"]["Moon"]["passed"]


def test_rejects_duplicate_body_and_invalid_error():
    report = {"body": "Sun", "results": [{"longitude_error_arcsec": 1, "latitude_error_arcsec": 1}]}
    with pytest.raises(ValueError):
        summarize_horizons_acceptance([report, report], tolerances_arcsec=tolerances())
    bad = {"body": "Sun", "results": [{"longitude_error_arcsec": float("nan"), "latitude_error_arcsec": 1}]}
    with pytest.raises(ValueError):
        summarize_horizons_acceptance([bad], tolerances_arcsec=tolerances())
