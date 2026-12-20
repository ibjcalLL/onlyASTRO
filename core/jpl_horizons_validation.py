"""Offline validation of archived JPL Horizons quantity-31 fixtures.

Live Horizons retrieval is intentionally separate. This runner consumes
reviewed JSON captures and compares longitude and latitude at every TT epoch
with JyotiSangam's engine using the documented UTC≈UT1 input convention.
"""
import json
from math import isfinite
from pathlib import Path

from core.ephemeris_validation import compare_longitude
from core.precision_ephemeris import (
    planetary_ecliptic_coordinates,
    tt_to_utc_julian_day,
)


SUPPORTED_BODIES = {
    "Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter",
    "Saturn", "Uranus", "Neptune", "Pluto",
}

TARGET_IDS = {
    "Sun": "10", "Moon": "301", "Mercury": "199", "Venus": "299",
    "Mars": "499", "Jupiter": "599", "Saturn": "699",
    "Uranus": "799", "Neptune": "899", "Pluto": "999",
}


def validate_fixture_metadata(fixture):
    """Reject fixtures whose target, centre, time scale or API provenance is unclear."""
    if not isinstance(fixture, dict):
        raise TypeError("Horizons fixture must be a JSON object.")
    required = (
        "source", "api_endpoint", "api_signature", "target", "target_id",
        "centre", "ephemeris_type", "time_scale", "quantity",
        "api_parameters", "values",
    )
    missing = [key for key in required if key not in fixture]
    if missing:
        raise ValueError("Horizons fixture is missing: " + ", ".join(missing))
    if fixture["source"] != "NASA/JPL Horizons API":
        raise ValueError("Fixture source must identify NASA/JPL Horizons API.")
    if not isinstance(fixture["api_signature"], dict) or not fixture["api_signature"].get("version"):
        raise ValueError("Fixture must preserve the versioned Horizons API signature.")
    if fixture["ephemeris_type"] != "OBSERVER" or fixture["quantity"] != 31:
        raise ValueError("Only observer quantity-31 fixtures are supported.")
    if fixture["centre"] != "Earth geocentre (500@399)":
        raise ValueError("Fixture centre must be the Earth geocentre (500@399).")
    if fixture["time_scale"] != "TT":
        raise ValueError("Fixture epochs must be expressed in TT.")
    body = fixture["target"]
    if body not in SUPPORTED_BODIES:
        raise ValueError("Unsupported reference target: " + str(body))
    if str(fixture["target_id"]) != TARGET_IDS[body]:
        raise ValueError("Fixture target ID does not match its named body.")
    if not isinstance(fixture["values"], list) or not fixture["values"]:
        raise ValueError("Fixture must contain at least one reference epoch.")
    params = fixture["api_parameters"]
    if not isinstance(params, dict):
        raise TypeError("Fixture API parameters must be an object.")
    if params.get("CENTER") != "500@399" or params.get("TIME_TYPE") != "TT":
        raise ValueError("Fixture API parameters disagree with centre/time-scale metadata.")
    if params.get("EPHEM_TYPE") != "OBSERVER" or params.get("QUANTITIES") != "'31'":
        raise ValueError("Fixture API parameters disagree with observer quantity 31.")
    previous_jd = None
    for row in fixture["values"]:
        if not isinstance(row, dict):
            raise TypeError("Each reference epoch must be an object.")
        for key in ("julian_day_tt", "longitude_deg", "latitude_deg"):
            value = row.get(key)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(float(value)):
                raise ValueError("Each reference epoch needs finite numeric " + key + ".")
        if not 0.0 <= float(row["longitude_deg"]) < 360.0:
            raise ValueError("Reference longitude must be in [0, 360).")
        if not -90.0 <= float(row["latitude_deg"]) <= 90.0:
            raise ValueError("Reference latitude must be in [-90, 90].")
        jd = float(row["julian_day_tt"])
        if previous_jd is not None and jd <= previous_jd:
            raise ValueError("Reference epochs must be strictly increasing.")
        previous_jd = jd
    return fixture


def load_horizons_fixture(path):
    """Load and validate one archived JSON fixture."""
    fixture = json.loads(Path(path).read_text(encoding="utf-8"))
    return validate_fixture_metadata(fixture)


def compare_horizons_fixture(fixture, *, calculator=None, tolerance_arcsec=60.0):
    """Compare every archived TT longitude and latitude with the engine.

    Longitude differences wrap at 0/360 degrees. Latitude differences are
    linear. The common tolerance defaults to the adapter's approximate
    one-arcminute accuracy; it is not evidence of arcsecond precision.
    """
    validate_fixture_metadata(fixture)
    if isinstance(tolerance_arcsec, bool) or not isinstance(tolerance_arcsec, (int, float)):
        raise TypeError("Tolerance must be numeric.")
    if not isfinite(float(tolerance_arcsec)) or tolerance_arcsec <= 0:
        raise ValueError("Tolerance must be finite and positive.")
    calculate = planetary_ecliptic_coordinates if calculator is None else calculator
    results = []
    for row in fixture["values"]:
        utc_jd = tt_to_utc_julian_day(row["julian_day_tt"])
        positions = calculate(utc_jd)
        body = fixture["target"]
        if body not in positions:
            raise KeyError("Engine output does not contain " + body)
        coordinate = positions[body]
        if not isinstance(coordinate, dict) or not {"longitude_deg", "latitude_deg"} <= set(coordinate):
            raise ValueError("Coordinate calculator must return longitude_deg and latitude_deg.")
        longitude = compare_longitude(
            coordinate["longitude_deg"],
            {
                "body": body,
                "julian_day": row["julian_day_tt"],
                "longitude_deg": row["longitude_deg"],
                "tolerance_arcsec": tolerance_arcsec,
            },
        )
        latitude_error = abs(float(coordinate["latitude_deg"]) - float(row["latitude_deg"])) * 3600.0
        epoch_result = {
            "body": body,
            "julian_day_tt": float(row["julian_day_tt"]),
            "longitude_error_arcsec": longitude["difference_arcsec"],
            "latitude_error_arcsec": latitude_error,
            "longitude_passed": longitude["passed"],
            "latitude_passed": latitude_error <= float(tolerance_arcsec),
            "passed": longitude["passed"] and latitude_error <= float(tolerance_arcsec),
            "tolerance_arcsec": float(tolerance_arcsec),
        }
        results.append(epoch_result)
    return {
        "body": fixture["target"],
        "api_version": fixture["api_signature"]["version"],
        "epochs_checked": len(results),
        "passed": all(row["passed"] for row in results),
        "max_longitude_error_arcsec": max(row["longitude_error_arcsec"] for row in results),
        "max_latitude_error_arcsec": max(row["latitude_error_arcsec"] for row in results),
        "tolerance_arcsec": float(tolerance_arcsec),
        "results": results,
    }


def validate_horizons_coverage(reports, *, required_bodies=None, minimum_epochs_per_body=3):
    """Require an explicit multi-body, multi-epoch validation coverage matrix.

    Reports are the per-fixture dictionaries returned by
    compare_horizons_fixture. This prevents a successful one-body or one-epoch
    run from being mistaken for a completed multi-body campaign.
    """
    if not isinstance(reports, (list, tuple)):
        raise TypeError("reports must be a list or tuple of fixture reports.")
    if isinstance(minimum_epochs_per_body, bool) or not isinstance(minimum_epochs_per_body, int):
        raise TypeError("minimum_epochs_per_body must be an integer.")
    if minimum_epochs_per_body < 1:
        raise ValueError("minimum_epochs_per_body must be at least one.")
    required = tuple(SUPPORTED_BODIES if required_bodies is None else required_bodies)
    if not required or len(set(required)) != len(required):
        raise ValueError("required_bodies must be a non-empty sequence without duplicates.")
    unsupported = sorted(set(required) - SUPPORTED_BODIES)
    if unsupported:
        raise ValueError("Unsupported required body names: " + ", ".join(unsupported))

    by_body = {}
    for report in reports:
        if not isinstance(report, dict):
            raise TypeError("Each fixture report must be a mapping.")
        body = report.get("body")
        if body not in SUPPORTED_BODIES:
            raise ValueError("Fixture report has an unsupported or missing body.")
        if body in by_body:
            raise ValueError("Duplicate fixture report for body: " + body)
        epochs = report.get("epochs_checked")
        if isinstance(epochs, bool) or not isinstance(epochs, int) or epochs < 0:
            raise ValueError("epochs_checked must be a non-negative integer.")
        by_body[body] = report

    missing = sorted(set(required) - set(by_body))
    insufficient = {
        body: by_body[body]["epochs_checked"]
        for body in required
        if body in by_body and by_body[body]["epochs_checked"] < minimum_epochs_per_body
    }
    failed = sorted(
        body for body in required
        if body in by_body and by_body[body].get("passed") is not True
    )
    covered = sorted(set(required) - set(missing) - set(insufficient) - set(failed))
    return {
        "required_bodies": list(required),
        "minimum_epochs_per_body": minimum_epochs_per_body,
        "covered_bodies": covered,
        "missing_bodies": missing,
        "insufficient_epoch_counts": insufficient,
        "failed_bodies": failed,
        "passed": not missing and not insufficient and not failed,
    }
