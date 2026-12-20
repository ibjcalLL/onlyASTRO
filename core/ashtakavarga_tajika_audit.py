"""Input validation primitives; not complete Ashtakavarga or Tajika engines."""
import math


def validate_sign_values(values, *, field="values", minimum=0, maximum=8):
    if not isinstance(values, (list, tuple)) or len(values) != 12:
        raise ValueError(f"{field} must contain exactly 12 sign values.")
    if any(isinstance(v, bool) or not isinstance(v, int) or not minimum <= v <= maximum for v in values):
        raise ValueError(f"{field} entries must be integers between {minimum} and {maximum}.")
    return tuple(values)


def validate_tajika_year(year):
    if isinstance(year, bool) or not isinstance(year, int) or not 1900 <= year <= 9990:
        raise ValueError("Tajika year must be an integer from 1900 through 9990.")
    return year


def validate_tajika_longitude(longitude, *, field="longitude"):
    if isinstance(longitude, bool) or not isinstance(longitude, (int, float)) or not math.isfinite(float(longitude)):
        raise ValueError(f"{field} must be a finite number.")
    return float(longitude) % 360.0
