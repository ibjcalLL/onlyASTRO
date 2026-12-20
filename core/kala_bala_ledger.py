"""Auditable aggregation for the eight traditional Kala Bala factors.

Factor values are supplied by independently tested calculators. This module
validates and totals them; it deliberately does not infer calendar or
astronomical inputs.
"""
from math import isfinite

PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
FACTORS = (
    "natonnata_bala", "paksha_bala", "tribhaga_bala", "varsha_bala",
    "masa_bala", "vara_bala", "hora_bala", "ayana_bala",
)


def aggregate_kala_bala(values, *, convention, require_factor_bounds=False):
    """Validate and aggregate eight factor values per planet, in virupas."""
    if not isinstance(values, dict):
        raise TypeError("values must be a mapping.")
    if not isinstance(require_factor_bounds, bool):
        raise TypeError("require_factor_bounds must be a boolean.")
    if set(values) != set(PLANETS):
        raise ValueError("values must contain exactly the seven classical planets.")
    if not isinstance(convention, str) or not convention.strip():
        raise ValueError("A non-empty source/convention label is required.")
    planets = {}
    for planet in PLANETS:
        row = values[planet]
        if not isinstance(row, dict) or set(row) != set(FACTORS):
            raise ValueError(f"{planet} must provide exactly the eight Kala Bala factors.")
        checked = {}
        for factor in FACTORS:
            value = row[factor]
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"{planet} {factor} must be numeric virupas.")
            value = float(value)
            if not isfinite(value) or value < 0:
                raise ValueError(f"{planet} {factor} must be finite and non-negative.")
            if require_factor_bounds and value > 60:
                raise ValueError(f"{planet} {factor} must be within 0..60 virupas.")
            checked[factor] = value
        total = sum(checked.values())
        planets[planet] = {
            "factors_virupas": checked,
            "total_virupas": round(total, 6),
            "total_rupas": round(total / 60.0, 6),
        }
    return {
        "component": "Kala Bala",
        "convention": convention.strip(),
        "factor_names": FACTORS,
        "unit": "virupa (60 virupas = 1 rupa)",
        "planets": planets,
        "calculation_boundary": "Aggregates supplied factor values; does not derive factor formulas.",
    }
