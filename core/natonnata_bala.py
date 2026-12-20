"""Natonnata Bala from local apparent solar hour angle."""
from math import isfinite

PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
DAY_PLANETS = {"Sun", "Jupiter", "Venus"}
NIGHT_PLANETS = {"Moon", "Mars", "Saturn"}


def calculate_natonnata_bala(apparent_solar_hour, *, convention):
    """Calculate diurnal/nocturnal strength from local apparent solar hour.

    Hour 12 is local apparent noon; hour 0/24 is local apparent midnight.
    Day planets (Sun/Jupiter/Venus) gain linearly from midnight to noon;
    night planets (Moon/Mars/Saturn) receive the complement. Mercury receives
    a constant 30 virupas. Input must already be corrected to local apparent
    solar time by a validated time/longitude engine.
    """
    if isinstance(apparent_solar_hour, bool) or not isinstance(apparent_solar_hour, (int, float)):
        raise TypeError("apparent_solar_hour must be numeric.")
    hour = float(apparent_solar_hour)
    if not isfinite(hour) or not 0.0 <= hour < 24.0:
        raise ValueError("apparent_solar_hour must be finite and in [0, 24).")
    if not isinstance(convention, str) or not convention.strip():
        raise ValueError("A named Natonnata Bala convention is required.")
    distance_from_midnight = min(hour, 24.0 - hour)
    day_strength = 60.0 * distance_from_midnight / 12.0
    result = {}
    for planet in PLANETS:
        value = (day_strength if planet in DAY_PLANETS else
                 60.0 - day_strength if planet in NIGHT_PLANETS else 30.0)
        result[planet] = {"virupas": round(value, 6), "rupas": round(value / 60.0, 6)}
    return {"component": "Natonnata Bala", "apparent_solar_hour": hour,
            "convention": convention.strip(), "planets": result,
            "limitations": ["Local apparent solar time must be calculated upstream; civil clock time is not an acceptable substitute."]}
