"""Offline comparison helpers for independently sourced ephemeris references.

This module deliberately does not fetch JPL Horizons at runtime. Reference
observations must be exported, reviewed and checked into test fixtures with
their Horizons query metadata so CI remains deterministic and reproducible.
"""
from math import isfinite


def angular_difference_degrees(first, second):
    """Return the smallest unsigned angular separation in degrees."""
    return abs((float(first) - float(second) + 180.0) % 360.0 - 180.0)


def validate_reference_case(case):
    """Validate one archived reference case before it enters a comparison."""
    if not isinstance(case, dict):
        raise TypeError("Reference case must be a mapping.")
    required = ("body", "julian_day", "longitude_deg", "tolerance_arcsec")
    missing = [key for key in required if key not in case]
    if missing:
        raise ValueError("Reference case is missing: " + ", ".join(missing))
    if not isinstance(case["body"], str) or not case["body"].strip():
        raise ValueError("Reference body must be a non-empty string.")
    for key in ("julian_day", "longitude_deg", "tolerance_arcsec"):
        value = case[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(key + " must be numeric.")
        if not isfinite(float(value)):
            raise ValueError(key + " must be finite.")
    if not 1_000_000.0 <= float(case["julian_day"]) <= 4_000_000.0:
        raise ValueError("Reference Julian Day is outside the supported range.")
    if not 0.0 <= float(case["longitude_deg"]) < 360.0:
        raise ValueError("Reference longitude must be in [0, 360).")
    if float(case["tolerance_arcsec"]) <= 0.0:
        raise ValueError("Reference tolerance must be positive.")
    return case


def compare_longitude(actual_degrees, reference_case):
    """Compare one computed longitude with a validated archived reference."""
    case = validate_reference_case(reference_case)
    if isinstance(actual_degrees, bool) or not isinstance(actual_degrees, (int, float)):
        raise TypeError("Computed longitude must be numeric.")
    if not isfinite(float(actual_degrees)):
        raise ValueError("Computed longitude must be finite.")
    difference = angular_difference_degrees(actual_degrees, case["longitude_deg"])
    difference_arcsec = difference * 3600.0
    tolerance = float(case["tolerance_arcsec"])
    return {
        "body": case["body"],
        "julian_day": float(case["julian_day"]),
        "difference_arcsec": difference_arcsec,
        "tolerance_arcsec": tolerance,
        "passed": difference_arcsec <= tolerance + max(1e-9, tolerance * 1e-12),
    }


def compare_reference_set(computed_positions, reference_cases):
    """Return deterministic per-body comparison results for archived cases."""
    if not isinstance(computed_positions, dict):
        raise TypeError("Computed positions must be a mapping.")
    if not isinstance(reference_cases, (list, tuple)):
        raise TypeError("Reference cases must be a list or tuple.")
    results = []
    for case in reference_cases:
        checked = validate_reference_case(case)
        body = checked["body"]
        if body not in computed_positions:
            raise KeyError("Computed positions do not contain " + body)
        results.append(compare_longitude(computed_positions[body], checked))
    return results
