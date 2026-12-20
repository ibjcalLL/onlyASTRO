"""Aggregate explicitly classified weighted aspects into signed planet totals."""
from math import isfinite
from core.drik_bala_contract import PLANETS


def aggregate_signed_drik_aspects(weighted_aspects, *, influence_classification, virupas_per_strength=60.0):
    if not isinstance(weighted_aspects, dict) or not isinstance(weighted_aspects.get("aspects"), list):
        raise ValueError("weighted_aspects must contain an aspects list.")
    if not isinstance(influence_classification, dict) or set(influence_classification) != set(PLANETS):
        raise ValueError("influence_classification must contain exactly seven classical planets.")
    signs = {}
    for planet, classification in influence_classification.items():
        if classification not in ("benefic", "malefic", "neutral"):
            raise ValueError(f"{planet} classification must be benefic, malefic or neutral.")
        signs[planet] = 1.0 if classification == "benefic" else -1.0 if classification == "malefic" else 0.0
    if isinstance(virupas_per_strength, bool) or not isinstance(virupas_per_strength, (int, float)):
        raise TypeError("virupas_per_strength must be numeric.")
    scale = float(virupas_per_strength)
    if not isfinite(scale) or scale < 0:
        raise ValueError("virupas_per_strength must be finite and non-negative.")
    totals = {planet: 0.0 for planet in PLANETS}
    contributions = {planet: [] for planet in PLANETS}
    for row in weighted_aspects["aspects"]:
        source, target = row.get("aspecting_planet"), row.get("aspected_planet")
        fraction = row.get("strength_fraction")
        if source not in signs or target not in totals or source == target:
            raise ValueError("aspect row contains invalid planet pair.")
        if isinstance(fraction, bool) or not isinstance(fraction, (int, float)) or not isfinite(float(fraction)) or not 0 <= fraction <= 1:
            raise ValueError("strength_fraction must be finite and between zero and one.")
        signed = signs[source] * float(fraction) * scale
        totals[target] += signed
        contributions[target].append({"aspecting_planet": source, "strength_fraction": float(fraction), "signed_virupas": round(signed, 8)})
    return {
        "status": "signed_drik_aspect_aggregation",
        "unit": "virupa",
        "planets": {p: {"drik_bala_virupas": round(totals[p], 8), "contributions": contributions[p]} for p in PLANETS},
        "classification_source": "caller_supplied",
        "strength_policy": weighted_aspects.get("strength_curve", "caller_supplied"),
        "limitations": ["Benefic/malefic classification is supplied, not derived from chart context.", "Scale and linear angular weighting are explicit policy inputs, not validated classical universal constants.", "Independent classical worked examples and expert review remain required."],
    }
