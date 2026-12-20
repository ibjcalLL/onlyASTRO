"""Offline validation of archived JPL Horizons quantity-31 fixtures.

Live Horizons retrieval is intentionally separate. This runner consumes
reviewed JSON captures and compares each TT epoch with JyotiSangam's current
geocentric longitude engine using the documented UTC≈UT1 input convention.
"""
import json
from pathlib import Path

from core.ephemeris_validation import compare_longitude
from core.precision_ephemeris import planetary_longitudes, tt_to_utc_julian_day


SUPPORTED_BODIES = {
    "Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter",
    "Saturn", "Uranus", "Neptune", "Pluto",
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
    if not isinstance(fixture["values"], list) or not fixture["values"]:
        raise ValueError("Fixture must contain at least one reference epoch.")
    params = fixture["api_parameters"]
    if not isinstance(params, dict):
        raise TypeError("Fixture API parameters must be an object.")
    if params.get("CENTER") != "500@399" or params.get("TIME_TYPE") != "TT":
        raise ValueError("Fixture API parameters disagree with centre/time-scale metadata.")
    if params.get("EPHEM_TYPE") != "OBSERVER" or params.get("QUANTITIES") != "'31'":
        raise ValueError("Fixture API parameters disagree with observer quantity 31.")
    return fixture


def load_horizons_fixture(path):
    """Load and validate one archived JSON fixture."""
    fixture = json.loads(Path(path).read_text(encoding="utf-8"))
    return validate_fixture_metadata(fixture)


def compare_horizons_fixture(fixture, *, calculator=None, tolerance_arcsec=60.0):
    """Compare every archived TT longitude with the engine; return per-epoch rows.

    The tolerance defaults to the adapter's documented approximate one-arcminute
    accuracy. It is an acceptance threshold, not evidence of arcsecond precision.
    """
    validate_fixture_metadata(fixture)
    if isinstance(tolerance_arcsec, bool) or not isinstance(tolerance_arcsec, (int, float)):
        raise TypeError("Tolerance must be numeric.")
    if tolerance_arcsec <= 0:
        raise ValueError("Tolerance must be positive.")
    calculate = planetary_longitudes if calculator is None else calculator
    results = []
    for row in fixture["values"]:
        if not isinstance(row, dict) or "julian_day_tt" not in row or "longitude_deg" not in row:
            raise ValueError("Each reference row needs TT Julian Day and longitude.")
        utc_jd = tt_to_utc_julian_day(row["julian_day_tt"])
        positions = calculate(utc_jd)
        if fixture["target"] not in positions:
            raise KeyError("Engine output does not contain " + fixture["target"])
        result = compare_longitude(
            positions[fixture["target"]],
            {
                "body": fixture["target"],
                "julian_day": row["julian_day_tt"],
                "longitude_deg": row["longitude_deg"],
                "tolerance_arcsec": tolerance_arcsec,
            },
        )
        result["julian_day_tt"] = float(row["julian_day_tt"])
        results.append(result)
    return {
        "body": fixture["target"],
        "api_version": fixture["api_signature"]["version"],
        "epochs_checked": len(results),
        "passed": all(row["passed"] for row in results),
        "max_error_arcsec": max(row["difference_arcsec"] for row in results),
        "tolerance_arcsec": float(tolerance_arcsec),
        "results": results,
    }
