"""Chart-driven orchestration for Vimshottari birth-time sensitivity analysis.

Each candidate is recalculated through the application's normal chart pipeline so
its sidereal Moon longitude is never guessed from a neighbouring birth time.
"""
from datetime import datetime
from math import isfinite

from core.astro_engine import calculate_chart
from core.dasha_sensitivity import compare_birth_time_sensitivity


def compare_birth_time_chart_sensitivity(samples, latitude, longitude):
    """Recalculate a chart for each candidate time and compare Dasha outcomes."""
    if isinstance(samples, (str, bytes)):
        raise TypeError("Samples must be an iterable of labelled mappings.")
    try:
        candidates = tuple(samples)
    except TypeError as exc:
        raise TypeError("Samples must be an iterable of labelled mappings.") from exc
    if len(candidates) < 2:
        raise ValueError("At least two candidate birth times are required.")

    for name, value, lower, upper in (
        ("latitude", latitude, -90.0, 90.0),
        ("longitude", longitude, -180.0, 180.0),
    ):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name.title()} must be a finite number.")
        if not isfinite(float(value)) or not lower <= float(value) <= upper:
            raise ValueError(f"{name.title()} must be within [{lower}, {upper}].")

    sensitivity_samples = []
    for candidate in candidates:
        if not hasattr(candidate, "get"):
            raise TypeError("Each candidate must be a mapping.")
        birth_utc = candidate.get("birth_utc")
        if not isinstance(birth_utc, datetime):
            raise TypeError("Each candidate birth_utc must be a datetime.")
        if birth_utc.tzinfo is None or birth_utc.utcoffset() is None:
            raise ValueError("Each candidate birth_utc must be timezone-aware.")
        chart = calculate_chart(birth_utc, float(latitude), float(longitude))
        sensitivity_samples.append({
            "label": candidate.get("label"),
            "birth_utc": birth_utc,
            "moon_sidereal_longitude": chart["positions"]["Moon"],
        })

    comparison = compare_birth_time_sensitivity(sensitivity_samples)
    comparison["calculation_provenance"] = {
        "chart_engine": "JyotiSangam core.astro_engine.calculate_chart",
        "ayanamsa_model": "Lahiri IENA mean polynomial (nutation excluded)",
        "ephemeris": "Application precision_ephemeris / Astronomy Engine pipeline",
        "coordinates": {
            "latitude": float(latitude),
            "longitude": float(longitude),
            "source": "same confirmed birthplace coordinates for every sample",
        },
        "recalculated_chart_count": len(sensitivity_samples),
    }
    return comparison
