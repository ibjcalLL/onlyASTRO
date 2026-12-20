"""Hora Bala from a convention-resolved planetary-hour lord."""
from math import isfinite

PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")


def calculate_hora_bala(hora_lord, *, maximum_virupas=60.0, convention):
    """Award configured Hora Bala to the supplied planetary-hour ruler.

    The Chaldean sequence, sunrise/sunset durations, daylight-saving handling
    and local apparent-time rules are resolved upstream, not guessed here.
    """
    if hora_lord not in PLANETS:
        raise ValueError("hora_lord must be one of the seven classical planets.")
    if isinstance(maximum_virupas, bool) or not isinstance(maximum_virupas, (int, float)):
        raise TypeError("maximum_virupas must be numeric.")
    maximum = float(maximum_virupas)
    if not isfinite(maximum) or maximum <= 0:
        raise ValueError("maximum_virupas must be finite and positive.")
    if not isinstance(convention, str) or not convention.strip():
        raise ValueError("A named Hora Bala convention is required.")
    planets = {planet: {"virupas": maximum if planet == hora_lord else 0.0,
                        "rupas": maximum / 60.0 if planet == hora_lord else 0.0}
               for planet in PLANETS}
    return {"component": "Hora Bala", "hora_lord": hora_lord,
            "maximum_virupas": maximum, "convention": convention.strip(),
            "planets": planets,
            "limitations": ["Hora lord and planetary-hour boundaries must be supplied by a validated local-time engine."]}
