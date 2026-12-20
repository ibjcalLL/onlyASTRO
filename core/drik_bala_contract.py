"""Evidence contract and reference comparator for Drik Bala."""
from math import isfinite
PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")

def validate_drik_bala_profile(profile):
    if not isinstance(profile, dict):
        raise TypeError("profile must be a mapping.")
    for key in ("convention_id", "source_reference", "aspect_model", "orb_policy", "benefic_malefic_classification", "weighting_method", "aggregation_method"):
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
        fid = fixture.get("fixture_id")
        if not isinstance(fid, str) or not fid.strip() or fid in seen:
            raise ValueError("fixture_id values must be non-empty and unique.")
        seen.add(fid)
        if not isinstance(fixture.get("source_reference"), str) or not fixture["source_reference"].strip():
            raise ValueError("each fixture requires source_reference.")
        values = fixture.get("expected_virupas")
        if not isinstance(values, dict) or set(values) != set(PLANETS):
            raise ValueError("each fixture must contain exactly seven classical planets.")
        for planet, value in values.items():
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(float(value)):
                raise ValueError(f"{planet} expected virupas must be finite numeric.")
    return {"status": "evidence_profile_valid", "convention_id": profile["convention_id"], "fixture_count": len(fixtures), "formula_implemented": False, "limitations": ["Profile validation does not establish source authority or fixture independence.", "No aspect geometry, aspect strength or Drik Bala formula is implemented."]}

def compare_drik_bala_reference_result(profile, fixture_id, calculated_virupas, tolerance=0.01):
    validate_drik_bala_profile(profile)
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
        comparisons[planet] = {"expected_virupas": expected, "calculated_virupas": float(value), "difference_virupas": round(difference, 8), "within_tolerance": abs(difference) <= tolerance}
    return {"fixture_id": fixture_id, "tolerance_virupas": float(tolerance), "passed": all(row["within_tolerance"] for row in comparisons.values()), "comparisons": comparisons}
