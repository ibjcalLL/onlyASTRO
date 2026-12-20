"""Vara Bala from a convention-resolved weekday ruler."""
from math import isfinite

PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")


def calculate_vara_bala(weekday_lord, *, maximum_virupas=45.0, convention):
    """Award configured Vara Bala to the supplied weekday lord.

    Weekday numbering, sunrise boundary, local civil-time conversion and
    weekday-lord resolution belong to the calendar layer and are not inferred.
    """
    if weekday_lord not in PLANETS:
        raise ValueError("weekday_lord must be one of the seven classical planets.")
    if isinstance(maximum_virupas, bool) or not isinstance(maximum_virupas, (int, float)):
        raise TypeError("maximum_virupas must be numeric.")
    maximum = float(maximum_virupas)
    if not isfinite(maximum) or maximum <= 0:
        raise ValueError("maximum_virupas must be finite and positive.")
    if not isinstance(convention, str) or not convention.strip():
        raise ValueError("A named Vara Bala convention is required.")
    planets = {planet: {"virupas": maximum if planet == weekday_lord else 0.0,
                        "rupas": maximum / 60.0 if planet == weekday_lord else 0.0}
               for planet in PLANETS}
    return {"component": "Vara Bala", "weekday_lord": weekday_lord,
            "maximum_virupas": maximum, "convention": convention.strip(),
            "planets": planets,
            "limitations": ["Weekday lord and day-boundary resolution must be supplied by a validated calendar engine."]}
