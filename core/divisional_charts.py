"""Parashari divisional-chart sign calculations (varga placements).

These routines calculate divisional signs from sidereal longitudes. They do not
calculate varga dignity, strength or interpretation; those are separate layers.
"""
from math import isfinite

SIGNS = ("Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
         "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces")

def _lon(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("Longitude must be numeric.")
    value = float(value)
    if not isfinite(value):
        raise ValueError("Longitude must be finite.")
    return value % 360.0

def _sign_start(sign, division):
    modality = sign % 3
    if division == 16:
        return (0, 4, 8)[modality]
    if division == 20:
        return (0, 8, 4)[modality]
    if division == 27:
        return (0, 3, 6)[modality]
    if division == 45:
        return (0, 4, 8)[modality]
    if division == 40:
        return 0 if sign % 2 == 0 else 6
    if division == 60:
        return 0 if sign % 2 == 0 else 6
    return sign

def divisional_sign(longitude, division):
    """Return the divisional sign for supported standard varga divisions."""
    allowed = {1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60}
    if division not in allowed:
        raise ValueError(f"Unsupported divisional chart D{division}.")
    lon = _lon(longitude)
    sign = int(lon // 30.0)
    within = lon - sign * 30.0
    if division == 1:
        result = sign
    elif division == 2:
        result = (4 if sign % 2 == 0 else 3) if within < 15 else (3 if sign % 2 == 0 else 4)
    elif division == 3:
        result = (sign + 4 * int(within // 10.0)) % 12
    elif division == 4:
        result = (sign + 3 * int(within // 7.5)) % 12
    elif division == 7:
        result = (sign if sign % 2 == 0 else (sign + 6) % 12)
        result = (result + int(within // (30.0 / 7))) % 12
    elif division == 9:
        start = sign if sign % 3 == 0 else (sign + 8) % 12 if sign % 3 == 1 else (sign + 4) % 12
        result = (start + int(within // (30.0 / 9))) % 12
    elif division == 10:
        start = sign if sign % 2 == 0 else (sign + 8) % 12
        result = (start + int(within // 3.0)) % 12
    elif division == 12:
        result = (sign + int(within // 2.5)) % 12
    elif division in (16, 20, 27, 40, 45):
        start = _sign_start(sign, division)
        result = (start + int(within // (30.0 / division))) % 12
    elif division == 24:
        start = 4 if sign % 2 == 0 else 3
        result = (start + int(within // 1.25)) % 12
    elif division == 30:
        # Classical unequal Trimshamsha segments; even signs reverse the order.
        segments_odd = ((5, 0), (5, 10), (8, 8), (7, 2), (5, 6))
        segments_even = ((5, 1), (7, 5), (8, 11), (5, 9), (5, 7))
        segments = segments_odd if sign % 2 == 0 else segments_even
        cursor = 0.0
        result = sign
        for width, target in segments:
            if within < cursor + width or width == segments[-1][0] and cursor + width >= 30:
                result = target
                break
            cursor += width
    else:  # D60: half-degree divisions; odd signs start Aries, even signs Libra.
        start = _sign_start(sign, 60)
        result = (start + int(within // 0.5)) % 12
    return SIGNS[result]

def calculate_divisional_charts(
    positions,
    divisions=(1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60),
    *,
    ascendant_longitude=None,
):
    """Return planetary vargas and, when supplied, the matching varga ascendants.

    The optional ascendant is calculated with exactly the same divisional
    mapping as the planets. Omitting it preserves the legacy output and
    prevents a missing birth-time Ascendant from being silently fabricated.
    """
    if not isinstance(positions, dict):
        raise TypeError("positions must be a mapping of planet names to longitudes.")
    if not positions:
        raise ValueError("positions must contain at least one planetary longitude.")
    if not isinstance(divisions, (list, tuple)) or not divisions:
        raise ValueError("divisions must be a non-empty list or tuple.")
    if len(set(divisions)) != len(divisions):
        raise ValueError("divisions must not contain duplicates.")
    allowed = {1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60}
    for division in divisions:
        if isinstance(division, bool) or not isinstance(division, int):
            raise TypeError("Each divisional chart number must be an integer.")
        if division not in allowed:
            raise ValueError(f"Unsupported divisional chart D{division}.")
    ascendant = None if ascendant_longitude is None else _lon(ascendant_longitude)
    charts = {}
    ascendant_charts = {}
    for division in divisions:
        key = f"D{division}"
        charts[key] = {
            planet: divisional_sign(longitude, division)
            for planet, longitude in positions.items()
        }
        if ascendant is not None:
            ascendant_charts[key] = divisional_sign(ascendant, division)
    return {
        "charts": charts,
        "ascendant_charts": ascendant_charts if ascendant is not None else None,
        "method": "Standard sign-varga mapping; D30 uses unequal classical segments.",
        "limitations": [
            "Varga placements are sign-only; varga dignity and interpretation are separate layers.",
            "D60 is highly birth-time sensitive; small time errors can change placements.",
            "Some divisional mapping conventions vary by text and lineage.",
        ],
    }
