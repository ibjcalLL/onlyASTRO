"""Independent reference-coverage gate for Cheshta Bala evidence profiles.

This validates declared fixture coverage and source identifiers only. It does
not certify source authority, independence, or formula correctness.
"""
from core.cheshta_bala_contract import PLANETS

REQUIRED_CASES = ("direct", "stationary", "retrograde", "boundary", "representative")


def validate_cheshta_bala_reference_coverage(profile):
    """Require all seven planets across five declared motion/boundary cases."""
    if not isinstance(profile, dict):
        raise TypeError("profile must be a mapping.")
    rows = profile.get("reference_coverage")
    if not isinstance(rows, list) or not rows:
        raise ValueError("reference_coverage must be a non-empty list.")
    seen_ids, source_ids = set(), set()
    coverage = {case: set() for case in REQUIRED_CASES}
    for row in rows:
        if not isinstance(row, dict):
            raise TypeError("each coverage record must be a mapping.")
        for key in ("fixture_id", "source_reference", "independent_source_id", "case"):
            value = row.get(key)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{key} must be a non-empty string.")
        if row["fixture_id"] in seen_ids:
            raise ValueError("fixture_id values must be unique.")
        seen_ids.add(row["fixture_id"])
        if row["case"] not in coverage:
            raise ValueError(f"unsupported coverage case: {row['case']}.")
        planets = row.get("planets")
        if not isinstance(planets, list) or not planets:
            raise ValueError("planets must be a non-empty list.")
        if len(planets) != len(set(planets)) or not set(planets).issubset(PLANETS):
            raise ValueError("planets must contain unique supported classical planets.")
        coverage[row["case"]].update(planets)
        source_ids.add(row["independent_source_id"])
    missing = {case: sorted(set(PLANETS) - planets)
               for case, planets in coverage.items() if set(PLANETS) - planets}
    if missing:
        raise ValueError(f"reference coverage incomplete by case: {missing}.")
    if len(source_ids) < 2:
        raise ValueError("at least two distinct independent_source_id values are required.")
    return {
        "status": "declared_reference_coverage_complete",
        "case_count": len(REQUIRED_CASES),
        "planet_count": len(PLANETS),
        "fixture_count": len(rows),
        "independent_source_count": len(source_ids),
        "formula_implemented": False,
        "limitations": [
            "Source identifiers and coverage labels are caller declarations, not verified independence.",
            "Coverage completeness does not prove source authority or numerical correctness.",
        ],
    }
