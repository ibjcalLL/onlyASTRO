"""Validate cyclic house-cusp geometry in either consistent orientation."""
import math


def validate_house_cusps(cusps):
    """Validate twelve distinct cusps forming exactly one 360-degree cycle.

    House numbering can traverse ecliptic longitude in either direction,
    depending on the chart coordinate convention. Accept a single monotonic
    ascending OR descending cycle; reject mixed order and multiple wraps.
    """
    if not isinstance(cusps, (list, tuple)) or len(cusps) != 12:
        return {"valid": False, "errors": ["Exactly twelve house cusps are required."]}
    values = []
    for index, value in enumerate(cusps):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            return {"valid": False, "errors": [f"Cusp {index + 1} must be finite."]}
        values.append(float(value) % 360.0)

    forward = [(values[(i + 1) % 12] - values[i]) % 360.0 for i in range(12)]
    reverse = [(values[i] - values[(i + 1) % 12]) % 360.0 for i in range(12)]
    errors = []
    if any(gap <= 1e-8 for gap in forward):
        errors.append("House cusps must be distinct.")
    forward_total = sum(forward)
    reverse_total = sum(reverse)
    if abs(forward_total - 360.0) <= 1e-6:
        direction, gaps = "ascending", forward
    elif abs(reverse_total - 360.0) <= 1e-6:
        direction, gaps = "descending", reverse
    else:
        errors.append("House cusp cycle must span exactly 360 degrees in one direction.")
        direction, gaps = "invalid", forward
    return {
        "valid": not errors,
        "errors": errors,
        "direction": direction,
        "gaps_degrees": gaps,
    }
