"""Opt-in Shadbala adapter for externally calculated Cheshta Bala."""
from core.shadbala_engine import calculate_shadbala
from core.shadbala_engine import COMPONENTS, MINIMUM_RUPAS
from core.cheshta_bala_provenance import retain_cheshta_bala_provenance


def calculate_shadbala_with_cheshta_provenance(component_inputs, cheshta_bala_inputs, *,
                                               convention, source_reference,
                                               calculation_method, motion_source_reference):
    """Replace supplied Cheshta Bala values with validated, traceable inputs.

    component_inputs must contain the other five Shadbala components for each
    classical planet. This adapter does not calculate any missing component.
    """
    expected = set(MINIMUM_RUPAS)
    if not isinstance(component_inputs, dict) or set(component_inputs) != expected:
        raise ValueError("component_inputs must contain exactly seven classical planets.")
    evidence = retain_cheshta_bala_provenance(
        cheshta_bala_inputs, convention=convention,
        source_reference=source_reference,
        calculation_method=calculation_method,
        motion_source_reference=motion_source_reference,
    )
    other_components = set(COMPONENTS) - {"cheshta_bala"}
    completed = {}
    for planet in MINIMUM_RUPAS:
        values = component_inputs[planet]
        if not isinstance(values, dict) or set(values) != other_components:
            raise ValueError(f"{planet} must supply exactly the five non-Cheshta components.")
        completed[planet] = dict(values)
        completed[planet]["cheshta_bala"] = evidence["planets"][planet]
    result = calculate_shadbala(completed)
    result["derived_components"] = {
        "cheshta_bala": {
            "source": "caller_calculated_values",
            "details": evidence,
        }
    }
    result["method_note"] += " Cheshta Bala values were supplied externally with retained motion and formula provenance."
    result["limitations"].append("This adapter validates supplied Cheshta Bala values; it does not calculate planetary motion or the traditional formula.")
    return result
