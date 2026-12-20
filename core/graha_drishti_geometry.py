"""Geometry-only Parashari graha-drishti target calculations.

This module identifies traditional aspect target angles from geocentric
sidereal longitudes. It does not calculate aspect strength or Drik Bala.
"""
from math import isfinite

PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
SPECIAL_ASPECTS = {
    "Mars": (90.0, 180.0, 270.0),
    "Jupiter": (120.0, 180.0, 240.0),
    "Saturn": (60.0, 180.0, 300.0),
}


def _longitude(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{label} must be numeric degrees.")
    value = float(value)
    if not isfinite(value):
        raise ValueError(f"{label} must be finite.")
    return value % 360.0


def calculate_graha_drishti_geometry(planetary_longitudes):
    """Return exact angular target geometry for the seven classical planets.

    Every planet aspects the seventh position; Mars additionally aspects
    fourth/eighth, Jupiter fifth/ninth, and Saturn third/tenth. Returned
    angular separation is the directed forward separation from the aspecting
    planet to the aspected planet. No orb, strength, sign classification,
    weighting, or Drik Bala value is inferred.
    """
    if not isinstance(planetary_longitudes, dict):
        raise TypeError("planetary_longitudes must be a mapping.")
    if set(planetary_longitudes) != set(PLANETS):
        missing = sorted(set(PLANETS) - set(planetary_longitudes))
        extra = sorted(set(planetary_longitudes) - set(PLANETS))
        details = []
        if missing:
            details.append("missing planets: " + ", ".join(missing))
        if extra:
            details.append("unsupported planets: " + ", ".join(extra))
        raise ValueError("; ".join(details))
    positions = {p: _longitude(planetary_longitudes[p], f"{p} longitude") for p in PLANETS}
    rows = []
    for source in PLANETS:
        targets = (180.0,) + SPECIAL_ASPECTS.get(source, ())
        for target in PLANETS:
            if target == source:
                continue
            separation = (positions[target] - positions[source]) % 360.0
            for target_angle in targets:
                error = abs((separation - target_angle + 180.0) % 360.0 - 180.0)
                rows.append({
                    "aspecting_planet": source,
                    "aspected_planet": target,
                    "target_angle_degrees": target_angle,
                    "directed_separation_degrees": round(separation, 8),
                    "angular_deviation_degrees": round(error, 8),
                    "is_exact": error <= 1e-8,
                })
    return {
        "status": "geometry_only",
        "convention": "parashari_graha_drishti_seventh_plus_special_aspects",
        "aspects": rows,
        "limitations": [
            "No aspect orb or fractional aspect strength is calculated.",
            "No benefic/malefic classification or signed Drik Bala is calculated.",
            "This convention must be reviewed against the selected classical source.",
        ],
    }
