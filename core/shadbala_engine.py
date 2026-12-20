"""Validated Shadbala component ledger for JyotiSangam.

This module aggregates explicitly supplied classical bala components. It does
not derive Sthana, Dig, Kala, Cheshta or Drik Bala from chart geometry; callers
must supply independently calculated component values in virupas.
"""
from math import isfinite

COMPONENTS = (
    "sthana_bala",
    "dig_bala",
    "kala_bala",
    "cheshta_bala",
    "naisargika_bala",
    "drik_bala",
)

# Traditional minimum total Shadbala requirements, expressed in rupas.
MINIMUM_RUPAS = {
    "Sun": 6.5,
    "Moon": 6.0,
    "Mars": 5.0,
    "Mercury": 7.0,
    "Jupiter": 6.5,
    "Venus": 5.5,
    "Saturn": 5.0,
}


def calculate_shadbala(component_inputs):
    """Validate and total six supplied component values for each classical planet.

    Input shape: {planet: {component_name: virupas, ...}, ...}.
    Every classical planet and all six components are mandatory. Additional
    planets/components are rejected to prevent accidental mixed conventions.
    """
    if not isinstance(component_inputs, dict):
        raise TypeError("component_inputs must be a mapping.")
    missing_planets = sorted(set(MINIMUM_RUPAS) - set(component_inputs))
    extra_planets = sorted(set(component_inputs) - set(MINIMUM_RUPAS))
    if missing_planets or extra_planets:
        details = []
        if missing_planets:
            details.append("missing planets: " + ", ".join(missing_planets))
        if extra_planets:
            details.append("unsupported planets: " + ", ".join(extra_planets))
        raise ValueError("; ".join(details))

    results = {}
    for planet in MINIMUM_RUPAS:
        values = component_inputs[planet]
        if not isinstance(values, dict):
            raise TypeError(f"{planet} component values must be a mapping.")
        missing = sorted(set(COMPONENTS) - set(values))
        extra = sorted(set(values) - set(COMPONENTS))
        if missing or extra:
            details = []
            if missing:
                details.append("missing components: " + ", ".join(missing))
            if extra:
                details.append("unsupported components: " + ", ".join(extra))
            raise ValueError(f"{planet}: " + "; ".join(details))
        checked = {}
        for component in COMPONENTS:
            value = values[component]
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"{planet} {component} must be numeric virupas.")
            value = float(value)
            if not isfinite(value) or value < 0:
                raise ValueError(f"{planet} {component} must be finite and non-negative.")
            checked[component] = value
        total_virupas = sum(checked.values())
        total_rupas = total_virupas / 60.0
        minimum = MINIMUM_RUPAS[planet]
        results[planet] = {
            "components_virupas": checked,
            "total_virupas": round(total_virupas, 4),
            "total_rupas": round(total_rupas, 4),
            "minimum_required_rupas": minimum,
            "minimum_met": total_rupas >= minimum,
            "ratio_to_minimum": round(total_rupas / minimum, 4),
        }
    return {
        "system": "Shadbala",
        "unit": "virupa (60 virupas = 1 rupa)",
        "component_names": COMPONENTS,
        "planets": results,
        "method_note": (
            "Totals aggregate six caller-supplied component values; no component "
            "is calculated by this module. Minimum thresholds are traditional "
            "reference values and may vary by textual convention."
        ),
        "limitations": [
            "Component calculation and source-convention validation are not implemented here.",
            "Do not interpret the minimum_met flag as a scientific measurement or a prediction.",
        ],
    }


# Classical natural-strength values in virupas. The descending sequence is
# Sun, Moon, Venus, Jupiter, Mercury, Mars, Saturn, in sevenths of 60.
# These are fixed traditional values, not measurements derived from a chart.
NAISARGIKA_BALA_VIRUPAS = {
    "Sun": 60.0,
    "Moon": 360.0 / 7.0,
    "Venus": 300.0 / 7.0,
    "Jupiter": 240.0 / 7.0,
    "Mercury": 180.0 / 7.0,
    "Mars": 120.0 / 7.0,
    "Saturn": 60.0 / 7.0,
}


def calculate_naisargika_bala():
    """Return the classical fixed natural-strength values in virupas and rupas.

    This implements only Naisargika Bala. It does not calculate the other five
    Shadbala components or a complete six-component total.
    """
    return {
        planet: {
            "virupas": round(value, 4),
            "rupas": round(value / 60.0, 4),
        }
        for planet, value in NAISARGIKA_BALA_VIRUPAS.items()
    }
