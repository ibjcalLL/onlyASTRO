"""Provenance-preserving boundary for externally calculated Cheshta Bala."""
from math import isfinite
from core.cheshta_bala_contract import PLANETS


def retain_cheshta_bala_provenance(calculated_virupas, *, convention,
                                    source_reference, calculation_method,
                                    motion_source_reference):
    """Validate seven supplied values and retain the declared evidence trail.

    Values are caller-calculated; this adapter intentionally does not derive
    planetary speeds, retrograde states, or Cheshta Bala.
    """
    if not isinstance(calculated_virupas, dict) or set(calculated_virupas) != set(PLANETS):
        raise ValueError("calculated_virupas must contain exactly seven classical planets.")
    for name, value in (("convention", convention), ("source_reference", source_reference),
                        ("calculation_method", calculation_method),
                        ("motion_source_reference", motion_source_reference)):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name} must be a non-empty string.")
    checked = {}
    for planet in PLANETS:
        value = calculated_virupas[planet]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{planet} Cheshta Bala must be numeric virupas.")
        value = float(value)
        if not isfinite(value) or not 0 <= value <= 60:
            raise ValueError(f"{planet} Cheshta Bala must be finite and within 0..60 virupas.")
        checked[planet] = value
    return {
        "status": "caller_calculated_values_with_provenance",
        "unit": "virupa",
        "planets": checked,
        "provenance": {
            "convention": convention.strip(),
            "source_reference": source_reference.strip(),
            "calculation_method": calculation_method.strip(),
            "motion_source_reference": motion_source_reference.strip(),
        },
        "input_origin": "caller_supplied_external_calculation",
        "formula_implemented_here": False,
    }
