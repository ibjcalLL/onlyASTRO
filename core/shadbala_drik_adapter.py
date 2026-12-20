"""Adapter that injects an explicitly calculated signed Drik Bala into Shadbala inputs."""
from copy import deepcopy
from core.drik_bala_contract import PLANETS
from core.shadbala_engine import calculate_shadbala


def calculate_shadbala_with_signed_drik(component_inputs, signed_drik_result):
    """Calculate Shadbala using signed Drik totals and preserve their provenance.

    The adapter does not calculate aspects or classify planets. It accepts the
    output of the signed Drik aggregation layer and replaces only each planet's
    drik_bala input before invoking the standard six-component ledger.
    """
    if not isinstance(component_inputs, dict) or set(component_inputs) != set(PLANETS):
        raise ValueError("component_inputs must contain exactly seven classical planets.")
    if not isinstance(signed_drik_result, dict) or not isinstance(signed_drik_result.get("planets"), dict):
        raise ValueError("signed_drik_result must contain a planets mapping.")
    if set(signed_drik_result["planets"]) != set(PLANETS):
        raise ValueError("signed Drik result must contain exactly seven classical planets.")
    if signed_drik_result.get("unit") != "virupa" or signed_drik_result.get("status") != "signed_drik_aspect_aggregation":
        raise ValueError("signed Drik result must declare the supported status and virupa unit.")
    merged = deepcopy(component_inputs)
    drik_provenance = {}
    for planet in PLANETS:
        row = signed_drik_result["planets"][planet]
        if not isinstance(row, dict) or "drik_bala_virupas" not in row:
            raise ValueError(f"{planet} signed Drik row is incomplete.")
        merged[planet] = dict(merged[planet])
        merged[planet]["drik_bala"] = row["drik_bala_virupas"]
        drik_provenance[planet] = {
            "contributions": deepcopy(row.get("contributions", [])),
            "classification_source": signed_drik_result.get("classification_source"),
            "strength_policy": signed_drik_result.get("strength_policy"),
        }
    result = calculate_shadbala(merged)
    result["drik_bala_provenance"] = drik_provenance
    result["method_note"] += " Signed Drik Bala was injected by the explicit adapter; its upstream policy and classifications remain caller-supplied."
    return result
