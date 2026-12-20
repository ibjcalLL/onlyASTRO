"""Strict validation contracts for Kundali report chart inputs."""
import math

CLASSICAL_PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")

def validate_kundali_chart(chart):
    if not isinstance(chart, dict):
        raise ValueError("Kundali chart must be a mapping.")
    for key in ("ascendant", "julian_day", "ayanamsa"):
        value = chart.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            raise ValueError(f"Kundali chart {key} must be a finite number.")
    if not 0 <= float(chart["ascendant"]) < 360:
        raise ValueError("Kundali ascendant must be in [0, 360).")
    if not 0 <= float(chart["ayanamsa"]) < 360:
        raise ValueError("Kundali ayanamsa must be in [0, 360).")
    positions = chart.get("positions")
    if not isinstance(positions, dict):
        raise ValueError("Kundali planetary positions must be a mapping.")
    for planet in CLASSICAL_PLANETS:
        value = positions.get(planet)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)) or not 0 <= float(value) < 360:
            raise ValueError(f"Kundali chart has an invalid {planet} longitude.")
    return {"valid": True, "planet_count": len(CLASSICAL_PLANETS), "house_system": "whole-sign"}
