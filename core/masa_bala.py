"""Masa Bala from a convention-resolved month lord."""
from math import isfinite

PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")


def calculate_masa_bala(month_lord, *, maximum_virupas=60.0, convention):
    """Award configured Masa Bala to the supplied month ruler.

    Month system, month boundary, intercalary-month handling, local calendar
    conversion and month-lord resolution belong to a validated calendar layer.
    """
    if month_lord not in PLANETS:
        raise ValueError("month_lord must be one of the seven classical planets.")
    if isinstance(maximum_virupas, bool) or not isinstance(maximum_virupas, (int, float)):
        raise TypeError("maximum_virupas must be numeric.")
    maximum = float(maximum_virupas)
    if not isfinite(maximum) or maximum <= 0:
        raise ValueError("maximum_virupas must be finite and positive.")
    if not isinstance(convention, str) or not convention.strip():
        raise ValueError("A named Masa Bala convention is required.")
    planets = {
        planet: {
            "virupas": maximum if planet == month_lord else 0.0,
            "rupas": maximum / 60.0 if planet == month_lord else 0.0,
        }
        for planet in PLANETS
    }
    return {
        "component": "Masa Bala",
        "month_lord": month_lord,
        "maximum_virupas": maximum,
        "convention": convention.strip(),
        "planets": planets,
        "limitations": [
            "Month system, intercalary-month handling and month-lord resolution must be supplied by a validated calendar engine."
        ],
    }
