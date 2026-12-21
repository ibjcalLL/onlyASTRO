"""Validated house assignment for whole-sign and cusp-based Kundali charts."""
import math


def _longitude(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{label} must be a real number")
    value = float(value)
    if not math.isfinite(value):
        raise ValueError(f"{label} must be finite")
    return value % 360.0


def whole_sign_house(planet_longitude, ascendant_longitude):
    """Return the 1-based whole-sign house for a tropical or sidereal pair."""
    planet = _longitude(planet_longitude, "planet_longitude")
    ascendant = _longitude(ascendant_longitude, "ascendant_longitude")
    return (int(planet // 30.0) - int(ascendant // 30.0)) % 12 + 1


def cusp_house(planet_longitude, cusps):
    """Assign a longitude to the house beginning at the matching cusp.

    Cusps must contain exactly twelve finite longitudes in house order.
    House intervals are half-open: a planet exactly on a cusp belongs to
    the house beginning at that cusp.
    """
    if not isinstance(cusps, (list, tuple)) or len(cusps) != 12:
        raise ValueError("cusps must contain exactly twelve ordered longitudes")
    values = [_longitude(value, f"cusps[{i}]") for i, value in enumerate(cusps)]
    gaps = [(values[(i + 1) % 12] - values[i]) % 360.0 for i in range(12)]
    if any(gap <= 1e-10 for gap in gaps):
        raise ValueError("cusps must be distinct and ordered around the zodiac")
    if abs(sum(gaps) - 360.0) > 1e-7:
        raise ValueError("cusps must form one complete zodiac cycle")
    planet = _longitude(planet_longitude, "planet_longitude")
    for index in range(12):
        start = values[index]
        end = values[(index + 1) % 12]
        span = (end - start) % 360.0
        offset = (planet - start) % 360.0
        if offset < span or math.isclose(offset, 0.0, abs_tol=1e-10):
            return index + 1
    raise ValueError("planet longitude could not be assigned to a cusp interval")
