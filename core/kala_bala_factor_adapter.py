"""Validated extraction of factor values from individual Bala calculators.

This adapter preserves calculator provenance and rejects mismatched or partial
planet ledgers before values can enter the aggregate Kala Bala calculation.
"""
from math import isfinite

PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")


def extract_factor_virupas(result, *, expected_component, factor_name):
    """Return a validated planet-to-virupa mapping and source metadata."""
    if not isinstance(result, dict):
        raise TypeError("calculator result must be a mapping.")
    if result.get("component") != expected_component:
        raise ValueError("calculator component does not match the requested factor.")
    convention = result.get("convention")
    if not isinstance(convention, str) or not convention.strip():
        raise ValueError("calculator result must identify its convention.")
    rows = result.get("planets")
    if not isinstance(rows, dict) or set(rows) != set(PLANETS):
        raise ValueError("calculator result must contain exactly seven classical planets.")
    values = {}
    for planet in PLANETS:
        row = rows[planet]
        if not isinstance(row, dict) or "virupas" not in row:
            raise ValueError(f"{planet} is missing its virupas value.")
        value = row["virupas"]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{planet} virupas must be numeric.")
        value = float(value)
        if not isfinite(value) or value < 0:
            raise ValueError(\n                f"{planet} virupas must be finite and non-negative; "\n                "strict factor bounds require values within 0..60 virupas."\n            )
        if "rupas" in row:
            rupas = row["rupas"]
            if isinstance(rupas, bool) or not isinstance(rupas, (int, float)):
                raise TypeError(f"{planet} rupas must be numeric.")
            rupas = float(rupas)
            if not isfinite(rupas) or rupas < 0:
                raise ValueError(f"{planet} rupas must be finite and non-negative.")
            if abs(rupas - value / 60.0) > 1e-6:
                raise ValueError(f"{planet} rupas must equal virupas / 60.")
        values[planet] = value
    metadata = {}
    for key in ("formula_id", "source_reference", "input_provenance"):
        if key in result:
            value = result[key]
            if not isinstance(value, str):
                raise TypeError(f"{key} must be a string when supplied.")
            if not value.strip():
                raise ValueError(f"{key} must be non-empty when supplied.")
            metadata[key] = value.strip()
    return {
        "factor_name": factor_name,
        "component": expected_component,
        "convention": convention.strip(),
        "unit": "virupa",
        "values": values,
        "formula_id": metadata.get("formula_id"),
        "source_reference": metadata.get("source_reference"),
        "input_provenance": metadata.get("input_provenance"),
    }
