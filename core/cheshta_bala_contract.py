"""Evidence contract for a future validated Cheshta Bala implementation.

This module validates a declared formula profile and compares externally
calculated values with declared reference fixtures. It does not calculate
Cheshta Bala or infer a traditional formula from motion inputs.
"""
from math import isfinite

PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")


def validate_cheshta_bala_formula_profile(profile):
    """Validate metadata and independent reference fixtures for a formula."""
    if not isinstance(profile, dict):
        raise TypeError("profile must be a mapping.")
    required = ("convention_id", "source_reference", "motion_definition",
                "time_scale_definition", "normalization_definition",
                "retrograde_rule", "sun_moon_rule")
    for key in required:
        if not isinstance(profile.get(key), str) or not profile[key].strip():
            raise ValueError(f"{key} must be a non-empty string.")
    if profile.get("unit") != "virupa":
        raise ValueError("unit must be 'virupa'.")
    fixtures = profile.get("reference_fixtures")
    if not isinstance(fixtures, list) or len(fixtures) < 2:
        raise ValueError("at least two reference fixtures are required.")
    seen = set()
    for fixture in fixtures:
        if not isinstance(fixture, dict):
            raise TypeError("each reference fixture must be a mapping.")
        fixture_id = fixture.get("fixture_id")
        if not isinstance(fixture_id, str) or not fixture_id.strip() or fixture_id in seen:
            raise ValueError("fixture_id values must be non-empty and unique.")
        seen.add(fixture_id)
        if not isinstance(fixture.get("source_reference"), str) or not fixture["source_reference"].strip():
            raise ValueError("each fixture requires source_reference.")
        values = fixture.get("expected_virupas")
        if not isinstance(values, dict) or set(values) != set(PLANETS):
            raise ValueError("each fixture must contain exactly seven classical planets.")
        for planet, value in values.items():
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"{planet} expected virupas must be numeric.")
            if not isfinite(float(value)) or not 0 <= float(value) <= 60:
                raise ValueError(f"{planet} expected virupas must be finite and within 0..60.")
    coverage_result = None
    if "reference_coverage" in profile:
        from core.cheshta_bala_reference_coverage import validate_cheshta_bala_reference_coverage
        coverage_result = validate_cheshta_bala_reference_coverage(profile)
    return {
        "status": "evidence_profile_valid",
        "convention_id": profile["convention_id"],
        "fixture_count": len(fixtures),
        "reference_coverage": coverage_result,
        "formula_implemented": True,
        "limitations": [
            "Profile validation does not establish source authority or fixture independence.",
            "Independent external numerical fixtures remain required for release acceptance.",
            "The formula calculator consumes caller-supplied ephemeris and derived Sun/Moon inputs.",
        ],
    }


def compare_cheshta_bala_reference_result(profile, fixture_id, calculated_virupas, tolerance=0.01):
    """Compare a caller's seven calculated values with one declared fixture."""
    validate_cheshta_bala_formula_profile(profile)
    if isinstance(tolerance, bool) or not isinstance(tolerance, (int, float)) or not isfinite(float(tolerance)) or tolerance < 0:
        raise ValueError("tolerance must be finite and non-negative.")
    fixture = next((row for row in profile["reference_fixtures"] if row["fixture_id"] == fixture_id), None)
    if fixture is None:
        raise ValueError("unknown fixture_id.")
    if not isinstance(calculated_virupas, dict) or set(calculated_virupas) != set(PLANETS):
        raise ValueError("calculated_virupas must contain exactly seven classical planets.")
    comparisons = {}
    for planet in PLANETS:
        value = calculated_virupas[planet]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(float(value)):
            raise ValueError(f"{planet} calculated virupas must be finite numeric.")
        expected = float(fixture["expected_virupas"][planet])
        difference = float(value) - expected
        comparisons[planet] = {"expected_virupas": expected,
                               "calculated_virupas": float(value),
                               "difference_virupas": round(difference, 8),
                               "within_tolerance": abs(difference) <= tolerance}
    return {"fixture_id": fixture_id, "tolerance_virupas": float(tolerance),
            "passed": all(row["within_tolerance"] for row in comparisons.values()),
            "comparisons": comparisons}
