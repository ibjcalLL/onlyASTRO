"""Varsha Bala from a convention-resolved year lord."""
from math import isfinite

PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")


def calculate_varsha_bala(year_lord, *, maximum_virupas=60.0, convention):
    """Award configured Varsha Bala to the supplied annual ruler.

    Solar/lunar year definition, year boundary, local calendar conversion and
    annual-lord resolution are supplied by a validated calendar layer.
    """
    if year_lord not in PLANETS:
        raise ValueError("year_lord must be one of the seven classical planets.")
    if isinstance(maximum_virupas, bool) or not isinstance(maximum_virupas, (int, float)):
        raise TypeError("maximum_virupas must be numeric.")
    maximum = float(maximum_virupas)
    if not isfinite(maximum) or maximum <= 0:
        raise ValueError("maximum_virupas must be finite and positive.")
    if not isinstance(convention, str) or not convention.strip():
        raise ValueError("A named Varsha Bala convention is required.")
    planets = {
        planet: {
            "virupas": maximum if planet == year_lord else 0.0,
            "rupas": maximum / 60.0 if planet == year_lord else 0.0,
        }
        for planet in PLANETS
    }
    return {
        "component": "Varsha Bala",
        "year_lord": year_lord,
        "maximum_virupas": maximum,
        "convention": convention.strip(),
        "planets": planets,
        "limitations": [
            "Year definition, annual boundary and year-lord resolution must be supplied by a validated calendar engine."
        ],
    }
