"""Conservative contract for Manglik/Kuja Dosha assessment."""
VALID_HOUSES = frozenset({1, 2, 4, 7, 8, 12})

def assess_manglik(placements, tradition="unspecified", cancellation_checks=None):
    if not isinstance(placements, dict):
        raise ValueError("placements must be a mapping")
    mars_house = placements.get("mars_house")
    if mars_house is not None and (not isinstance(mars_house, int) or not 1 <= mars_house <= 12):
        raise ValueError("mars_house must be an integer from 1 to 12")
    if not tradition or not str(tradition).strip():
        raise ValueError("tradition is required")
    checks = cancellation_checks or {}
    if not isinstance(checks, dict):
        raise ValueError("cancellation_checks must be a mapping")
    if mars_house is None:
        status = "not_assessed"
    elif mars_house in VALID_HOUSES:
        status = "potential_manglik_indication"
    else:
        status = "no_indication_under_selected_house_rule"
    return {"status": status, "mars_house": mars_house, "tradition": tradition,
            "cancellation_checks": checks,
            "cancellation_status": "assessed" if checks else "not_assessed",
            "disclaimer": "Traditional interpretive convention; not a scientific or deterministic compatibility measure."}
