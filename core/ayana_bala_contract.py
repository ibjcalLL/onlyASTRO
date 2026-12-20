"""Evidence contract and reference-result gate for future Ayana Bala work.

This module deliberately does not calculate Ayana Bala. It validates whether a
proposed implementation has declared enough convention and independent
reference evidence to be considered for integration.
"""
from math import isfinite

PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
REQUIRED_TEXT_FIELDS = (
    "convention_id",
    "source_reference",
    "coordinate_definition",
    "epoch_definition",
    "scaling_definition",
)


def validate_ayana_bala_formula_profile(profile):
    """Validate a documented formula profile and two or more sourced fixtures.

    Each fixture contains fixture_id, source_reference and expected_virupas,
    where expected_virupas maps all seven classical planets to finite,
    non-negative virupa values. No formula is inferred or evaluated here.
    """
    if not isinstance(profile, dict):
        raise TypeError("profile must be a mapping.")
    for field in REQUIRED_TEXT_FIELDS:
        value = profile.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} must be a non-empty string.")

    if profile.get("unit") != "virupa":
        raise ValueError("Ayana Bala profile unit must be virupa.")

    polarity = profile.get("planet_polarity")
    if not isinstance(polarity, dict) or set(polarity) != set(PLANETS):
        raise ValueError("planet_polarity must define exactly seven classical planets.")
    for planet, rule in polarity.items():
        if not isinstance(rule, str) or not rule.strip():
            raise ValueError(f"{planet} polarity rule must be a non-empty string.")

    fixtures = profile.get("reference_fixtures")
    if not isinstance(fixtures, list) or len(fixtures) < 2:
        raise ValueError("at least two independent reference fixtures are required.")
    seen = set()
    checked_fixtures = []
    for fixture in fixtures:
        if not isinstance(fixture, dict):
            raise TypeError("each reference fixture must be a mapping.")
        fixture_id = fixture.get("fixture_id")
        source = fixture.get("source_reference")
        expected = fixture.get("expected_virupas")
        if not isinstance(fixture_id, str) or not fixture_id.strip():
            raise ValueError("each fixture requires a non-empty fixture_id.")
        if fixture_id in seen:
            raise ValueError("reference fixture identifiers must be unique.")
        seen.add(fixture_id)
        if not isinstance(source, str) or not source.strip():
            raise ValueError(f"fixture {fixture_id} requires a source_reference.")
        independent_source_id = fixture.get("independent_source_id")
        if not isinstance(independent_source_id, str) or not independent_source_id.strip():
            raise ValueError(f"fixture {fixture_id} requires a non-empty independent_source_id.")
        if not isinstance(expected, dict) or set(expected) != set(PLANETS):
            raise ValueError(f"fixture {fixture_id} must provide all seven planets.")
        values = {}
        for planet in PLANETS:
            value = expected[planet]
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"fixture {fixture_id} {planet} must be numeric.")
            value = float(value)
            if not isfinite(value) or value < 0:
                raise ValueError(f"fixture {fixture_id} {planet} must be finite and non-negative.")
            values[planet] = value
        checked_fixtures.append({
            "fixture_id": fixture_id.strip(),
            "source_reference": source.strip(),
            "independent_source_id": independent_source_id.strip(),
            "expected_virupas": values,
        })

    independent_sources = {
        fixture["independent_source_id"] for fixture in checked_fixtures
    }
    if len(independent_sources) < 2:
        raise ValueError("at least two distinct independent_source_id values are required.")

    return {
        "status": "evidence_profile_valid",
        "convention_id": profile["convention_id"].strip(),
        "unit": "virupa",
        "reference_fixture_count": len(checked_fixtures),
        "independent_source_count": len(independent_sources),
        "reference_fixtures": checked_fixtures,
        "calculation_boundary": (
            "Evidence profile validated; this does not implement or validate "
            "the Ayana Bala formula."
        ),
    }


def compare_ayana_bala_reference_result(profile, fixture_id, calculated_virupas, *, tolerance=0.01):
    """Compare a candidate result with one declared fixture, without calculating it."""
    validated = validate_ayana_bala_formula_profile(profile)
    if isinstance(tolerance, bool) or not isinstance(tolerance, (int, float)):
        raise TypeError("tolerance must be numeric.")
    tolerance = float(tolerance)
    if not isfinite(tolerance) or tolerance < 0:
        raise ValueError("tolerance must be finite and non-negative.")
    fixture = next(
        (item for item in validated["reference_fixtures"] if item["fixture_id"] == fixture_id),
        None,
    )
    if fixture is None:
        raise ValueError("unknown Ayana Bala reference fixture.")
    if not isinstance(calculated_virupas, dict) or set(calculated_virupas) != set(PLANETS):
        raise ValueError("calculated_virupas must contain exactly seven classical planets.")
    differences = {}
    for planet in PLANETS:
        value = calculated_virupas[planet]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{planet} calculated value must be numeric.")
        value = float(value)
        if not isfinite(value) or value < 0:
            raise ValueError(f"{planet} calculated value must be finite and non-negative.")
        differences[planet] = abs(value - fixture["expected_virupas"][planet])
    return {
        "fixture_id": fixture_id,
        "tolerance_virupas": tolerance,
        "differences_virupas": differences,
        "passed": all(value <= tolerance for value in differences.values()),
        "calculation_boundary": "Reference comparison only; formula correctness requires independent review.",
    }
