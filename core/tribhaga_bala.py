"""Tribhaga Bala from an explicitly resolved day/night third lord."""
from math import isfinite

PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")


def calculate_tribhaga_bala(third_lord, *, maximum_virupas=60.0, convention):
    """Award the configured strength to the supplied current third's lord.

    Day/night segmentation and the lord sequence are deliberately resolved
    upstream under a named tradition; this function validates and scores the
    resolved lord without guessing sunrise/sunset or sequence rules.
    """
    if third_lord not in PLANETS:
        raise ValueError("third_lord must be one of the seven classical planets.")
    if isinstance(maximum_virupas, bool) or not isinstance(maximum_virupas, (int, float)):
        raise TypeError("maximum_virupas must be numeric.")
    maximum = float(maximum_virupas)
    if not isfinite(maximum) or maximum <= 0:
        raise ValueError("maximum_virupas must be finite and positive.")
    if not isinstance(convention, str) or not convention.strip():
        raise ValueError("A named Tribhaga Bala convention is required.")
    planets = {planet: {"virupas": maximum if planet == third_lord else 0.0,
                        "rupas": maximum / 60.0 if planet == third_lord else 0.0}
               for planet in PLANETS}
    return {"component": "Tribhaga Bala", "third_lord": third_lord,
            "maximum_virupas": maximum, "convention": convention.strip(),
            "planets": planets,
            "limitations": ["Day/night third boundaries and lord sequence must be independently resolved upstream."]}
