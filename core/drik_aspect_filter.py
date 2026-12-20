"""Explicit orb filtering for graha-drishti geometry; no strength scoring."""
from math import isfinite
from core.graha_drishti_geometry import calculate_graha_drishti_geometry


def filter_graha_drishti_aspects(planetary_longitudes, *, maximum_orb_degrees):
    """Filter geometry rows by a caller-declared maximum angular deviation.

    The orb is a shared, explicit policy input. This function deliberately
    does not infer a traditional orb, convert deviation to strength, classify
    benefics/malefics, or produce Drik Bala.
    """
    if isinstance(maximum_orb_degrees, bool) or not isinstance(maximum_orb_degrees, (int, float)):
        raise TypeError("maximum_orb_degrees must be numeric.")
    orb = float(maximum_orb_degrees)
    if not isfinite(orb) or not 0.0 <= orb <= 180.0:
        raise ValueError("maximum_orb_degrees must be finite and between 0 and 180.")
    geometry = calculate_graha_drishti_geometry(planetary_longitudes)
    included = [row for row in geometry["aspects"] if row["angular_deviation_degrees"] <= orb]
    return {
        "status": "orb_filtered_geometry_only",
        "maximum_orb_degrees": orb,
        "aspect_count": len(included),
        "aspects": included,
        "formula_implemented": False,
        "limitations": [
            "The orb is caller-selected and is not asserted as a classical universal rule.",
            "No aspect-strength weighting or signed Drik Bala aggregation is performed.",
        ],
    }
