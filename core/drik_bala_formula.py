"""BPHS Drik Bala using the explicitly selected Raman worked-table convention.

The six-piece BPHS Ch. 26 degree-aspect curve is augmented by the flat
Mars/Jupiter/Saturn special-aspect additions printed in B. V. Raman,
Graha and Bhava Balas (1942), Ch. VIII. Drik Bala is one quarter of the
signed Drishti Pinda. Benefic/malefic status is caller-supplied because
waxing/waning Moon and Mercury association require chart-context rules.

This implementation does NOT resolve the alternate wording in BPHS 27.19
that says to super-add the entire Mercury and Jupiter aspect. That variant
must be a separately named convention, not silently mixed into this one.
"""
from math import isfinite
from core.drik_bala_contract import PLANETS
from core.signed_drik_aggregation import aggregate_signed_drik_aspects

CONVENTION_ID = "bphs_ch26_degree_curve_raman_1942_special_additions_quarter_pinda"
SOURCE_REFERENCE = "B. V. Raman, Graha and Bhava Balas (1942), Chapter VIII; BPHS Chapters 26.6-12 and 27.19"


def _finite_longitude(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be numeric degrees.")
    value = float(value)
    if not isfinite(value):
        raise ValueError(f"{name} must be finite.")
    return value % 360.0


def aspect_strength_virupas(angle_degrees, aspecting_planet):
    """Return degree-based Drishti Pinda for one directed 0..360° aspect."""
    if isinstance(angle_degrees, bool) or not isinstance(angle_degrees, (int, float)):
        raise TypeError("angle_degrees must be numeric.")
    angle = float(angle_degrees)
    if not isfinite(angle) or not 0.0 <= angle <= 360.0:
        raise ValueError("angle_degrees must be finite and within 0..360.")
    if aspecting_planet not in PLANETS:
        raise ValueError("aspecting_planet must be a classical planet.")
    if angle < 30.0 or angle >= 300.0:
        base = 0.0
    elif angle < 60.0:
        base = (angle - 30.0) / 2.0
    elif angle < 90.0:
        base = angle - 45.0
    elif angle < 120.0:
        base = (120.0 - angle) / 2.0 + 30.0
    elif angle < 150.0:
        base = 150.0 - angle
    elif angle < 180.0:
        base = (angle - 150.0) * 2.0
    else:
        base = (300.0 - angle) / 2.0
    extra = 0.0
    if aspecting_planet == "Mars" and (90.0 <= angle < 120.0 or 210.0 <= angle < 240.0):
        extra = 15.0
    elif aspecting_planet == "Jupiter" and (120.0 <= angle < 150.0 or 240.0 <= angle < 270.0):
        extra = 30.0
    elif aspecting_planet == "Saturn" and (60.0 <= angle < 90.0 or 270.0 <= angle < 300.0):
        extra = 45.0
    return round(base + extra, 8)


def calculate_drik_bala(planetary_longitudes, *, influence_classification,
                        convention_id=CONVENTION_ID):
    """Calculate seven signed Drik Bala totals in virupas."""
    if not isinstance(planetary_longitudes, dict) or set(planetary_longitudes) != set(PLANETS):
        raise ValueError("planetary_longitudes must contain exactly seven classical planets.")
    if not isinstance(convention_id, str) or not convention_id.strip():
        raise ValueError("convention_id must be a non-empty string.")
    positions = {p: _finite_longitude(planetary_longitudes[p], f"{p} longitude") for p in PLANETS}
    rows = []
    for source in PLANETS:
        for target in PLANETS:
            if source == target:
                continue
            angle = (positions[target] - positions[source]) % 360.0
            strength = aspect_strength_virupas(angle, source)
            rows.append({"aspecting_planet": source, "aspected_planet": target,
                         "directed_angle_degrees": round(angle, 8),
                         "aspect_strength_virupas": strength})
    weighted = {
        "strength_curve": "BPHS_Ch26_degree_curve_Raman_1942_special_additions",
        "aspects": [{**row, "strength_fraction": row["aspect_strength_virupas"] / 60.0}
                    for row in rows],
    }
    aggregation = aggregate_signed_drik_aspects(
        weighted, influence_classification=influence_classification,
        virupas_per_strength=15.0,
    )
    return {
        **aggregation, "component": "Drik Bala",
        "convention_id": convention_id.strip(), "source_reference": SOURCE_REFERENCE,
        "aspect_model": "all_ordered_pairs_degree_aspect_no_orb_cutoff",
        "aspect_count": len(rows), "aspect_rows": rows,
        "formula_implemented": True,
        "limitations": [
            "Raman 1942 flat special-aspect additions are selected; BPHS 26.9-12 has alternate planet-specific verse formulas.",
            "BPHS 27.19's full Mercury/Jupiter clause is not added in this quarter-Drishti-Pinda convention.",
            "Benefic/malefic/neutral classification is caller-supplied; Moon phase and Mercury association are not inferred.",
            "Independent worked-example validation is required before release acceptance.",
        ],
    }
