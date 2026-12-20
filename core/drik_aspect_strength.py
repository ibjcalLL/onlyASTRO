"""Configurable angular-deviation weighting for graha-drishti geometry.

The linear curve is an explicit computational policy, not a claim that it is
the universally correct classical Drik Bala strength formula.
"""
from math import isfinite


def score_graha_drishti_aspects(geometry_result, *, maximum_orb_degrees, curve="linear"):
    if not isinstance(geometry_result, dict) or not isinstance(geometry_result.get("aspects"), list):
        raise ValueError("geometry_result must contain an aspects list.")
    if curve != "linear":
        raise ValueError("only the explicitly named 'linear' curve is supported.")
    if isinstance(maximum_orb_degrees, bool) or not isinstance(maximum_orb_degrees, (int, float)):
        raise TypeError("maximum_orb_degrees must be numeric.")
    orb = float(maximum_orb_degrees)
    if not isfinite(orb) or not 0.0 < orb <= 180.0:
        raise ValueError("maximum_orb_degrees must be finite and in (0, 180].")
    scored = []
    for row in geometry_result["aspects"]:
        deviation = row.get("angular_deviation_degrees")
        if isinstance(deviation, bool) or not isinstance(deviation, (int, float)) or not isfinite(float(deviation)):
            raise ValueError("each aspect requires finite angular_deviation_degrees.")
        deviation = float(deviation)
        if deviation < 0:
            raise ValueError("angular deviation cannot be negative.")
        if deviation <= orb:
            scored.append({**row, "strength_fraction": round(max(0.0, 1.0 - deviation / orb), 8)})
    return {
        "status": "weighted_aspect_geometry",
        "strength_curve": "linear_declared_policy",
        "maximum_orb_degrees": orb,
        "aspects": scored,
        "limitations": ["Linear weighting is configurable engineering policy, not a validated universal classical formula.", "No sign classification or virupa conversion is performed."],
    }
