"""Provenance-aware validation for six-component Shadbala payloads."""
from math import isfinite

PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
COMPONENTS = (
    "sthana_bala", "dig_bala", "kala_bala",
    "cheshta_bala", "naisargika_bala", "drik_bala",
)


def validate_shadbala_payload(values, *, convention, source_kind="supplied"):
    """Validate complete component data without implying how it was derived."""
    if not isinstance(values, dict) or set(values) != set(PLANETS):
        raise ValueError("Exactly seven classical planets are required.")
    if not isinstance(convention, str) or not convention.strip():
        raise ValueError("A named calculation convention is required.")
    if source_kind not in ("supplied", "calculated", "reference"):
        raise ValueError("source_kind must be supplied, calculated or reference.")
    output = {}
    for planet in PLANETS:
        row = values[planet]
        if not isinstance(row, dict) or set(row) != set(COMPONENTS):
            raise ValueError(f"{planet} must contain all six Shadbala components.")
        checked = {}
        for component in COMPONENTS:
            raw = row[component]
            if isinstance(raw, bool) or not isinstance(raw, (int, float)):
                raise TypeError(f"{planet} {component} must be numeric.")
            number = float(raw)
            if not isfinite(number) or number < 0:
                raise ValueError(f"{planet} {component} must be finite and non-negative.")
            checked[component] = number
        total = sum(checked.values())
        output[planet] = {
            "components_virupas": checked,
            "total_virupas": round(total, 6),
            "total_rupas": round(total / 60.0, 6),
        }
    return {
        "system": "Shadbala",
        "convention": convention.strip(),
        "source_kind": source_kind,
        "component_names": COMPONENTS,
        "unit": "virupa (60 virupas = 1 rupa)",
        "planets": output,
    }
