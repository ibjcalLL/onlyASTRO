"""Numerical geometry checks for twelve supplied house cusp longitudes."""
from math import isfinite


def validate_cusp_geometry(cusps, *, minimum_arc_degrees=1e-7):
    """Return normalized cyclic cusp arcs, rejecting malformed geometry."""
    if not isinstance(cusps, dict) or set(cusps) != set(range(1, 13)):
        raise ValueError("cusps must map each house number 1..12 exactly once.")
    if isinstance(minimum_arc_degrees, bool) or not isinstance(minimum_arc_degrees, (int, float)):
        raise TypeError("minimum_arc_degrees must be numeric.")
    minimum = float(minimum_arc_degrees)
    if not isfinite(minimum) or minimum <= 0 or minimum >= 30:
        raise ValueError("minimum_arc_degrees must be finite and between 0 and 30.")
    normalized = {}
    for house in range(1, 13):
        value = cusps[house]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"Cusp {house} must be numeric degrees.")
        value = float(value)
        if not isfinite(value):
            raise ValueError(f"Cusp {house} must be finite.")
        normalized[house] = value % 360.0
    if len(set(normalized.values())) != 12:
        raise ValueError("All twelve cusp longitudes must be unique.")
    arcs = {}
    for house in range(1, 13):
        following = 1 if house == 12 else house + 1
        span = (normalized[following] - normalized[house]) % 360.0
        if span < minimum:
            raise ValueError(f"House arc {house} is degenerate.")
        arcs[house] = round(span, 10)
    if abs(sum(arcs.values()) - 360.0) > 1e-7:
        raise ValueError("Cusp arcs do not close to 360 degrees.")
    return {
        "cusps": normalized,
        "arc_spans_degrees": arcs,
        "total_arc_degrees": round(sum(arcs.values()), 10),
        "valid": True,
    }
