"""Provenance-preserving boundary for externally calculated Drik Bala."""
from math import isfinite
from core.drik_bala_contract import PLANETS

def retain_drik_bala_provenance(calculated_virupas, *, convention, source_reference, aspect_model, orb_policy, classification_method, weighting_method):
    if not isinstance(calculated_virupas, dict) or set(calculated_virupas) != set(PLANETS):
        raise ValueError("calculated_virupas must contain exactly seven classical planets.")
    metadata = {"convention":convention,"source_reference":source_reference,"aspect_model":aspect_model,"orb_policy":orb_policy,"classification_method":classification_method,"weighting_method":weighting_method}
    for name, value in metadata.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name} must be a non-empty string.")
    values = {}
    for planet in PLANETS:
        raw = calculated_virupas[planet]
        if isinstance(raw, bool) or not isinstance(raw, (int, float)):
            raise TypeError(f"{planet} Drik Bala must be numeric virupas.")
        value = float(raw)
        if not isfinite(value):
            raise ValueError(f"{planet} Drik Bala must be finite.")
        values[planet] = value
    return {"status":"caller_calculated_values_with_provenance","unit":"virupa","planets":values,"provenance":{k:v.strip() for k,v in metadata.items()},"formula_implemented_here":False}
