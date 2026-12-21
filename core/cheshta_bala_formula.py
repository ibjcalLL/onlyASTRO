"""BPHS Chapter 27 Cheshta Bala formula from supplied chart inputs.

Sun: Ayana Bala is used as Cheshta Bala; Moon: Paksha Bala is used.
For Mars through Saturn, the folded angular distance from Shighrocca to
the midpoint of mean and true longitude is divided by three to obtain virupas.
The calculator does not calculate ephemeris positions or the supplied
Sun/Moon Bala values.
"""
from math import isfinite

PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
DEFAULT_CONVENTION = "BPHS Chapter 27, verses 18 and 24-25"
DEFAULT_SOURCE_REFERENCE = "https://www.siva.sh/brihat-parashara-hora-shastra/27/21-25"


def _degrees(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be numeric degrees.")
    value = float(value)
    if not isfinite(value):
        raise ValueError(f"{name} must be finite.")
    return value % 360.0


def _virupas(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be numeric virupas.")
    value = float(value)
    if not isfinite(value) or not 0.0 <= value <= 60.0:
        raise ValueError(f"{name} must be finite and within 0..60 virupas.")
    return value


def calculate_cheshta_bala(
    planet, *, mean_longitude=None, true_longitude=None,
    shighrocca_longitude=None, ayana_bala=None, paksha_bala=None,
):
    """Calculate one planet's BPHS Cheshta Bala in virupas."""
    if planet not in PLANETS:
        raise ValueError("planet must be one of the seven classical planets.")
    if planet == "Sun":
        if ayana_bala is None:
            raise ValueError("Sun Cheshta Bala requires independently calculated Ayana Bala.")
        return {"planet": planet, "virupas": _virupas(ayana_bala, "ayana_bala"),
                "method": "ayana_bala_as_cheshta_bala",
                "formula_reference": "BPHS Chapter 27, verse 18"}
    if planet == "Moon":
        if paksha_bala is None:
            raise ValueError("Moon Cheshta Bala requires independently calculated Paksha Bala.")
        return {"planet": planet, "virupas": _virupas(paksha_bala, "paksha_bala"),
                "method": "paksha_bala_as_cheshta_bala",
                "formula_reference": "BPHS Chapter 27, verse 18"}
    mean = _degrees(mean_longitude, "mean_longitude")
    true = _degrees(true_longitude, "true_longitude")
    apogee = _degrees(shighrocca_longitude, "shighrocca_longitude")
    # Longitudes are circular coordinates: use the midpoint along the shortest signed arc.
    delta = (true - mean + 180.0) % 360.0 - 180.0
    midpoint = (mean + delta / 2.0) % 360.0
    directed = (apogee - midpoint) % 360.0
    kendra = min(directed, 360.0 - directed)
    return {
        "planet": planet, "virupas": round(kendra / 3.0, 8),
        "mean_true_midpoint_degrees": round(midpoint, 8),
        "shighrocca_longitude_degrees": apogee,
        "cheshta_kendra_degrees": round(kendra, 8),
        "method": "shortest_shighrocca_to_mean_true_midpoint_arc_divided_by_three",
        "formula_reference": "BPHS Chapter 27, verses 24-25",
    }


def calculate_chart_cheshta_bala(inputs, *, convention=DEFAULT_CONVENTION,
                                  source_reference=DEFAULT_SOURCE_REFERENCE,
                                  motion_source_reference=None):
    """Calculate all seven values from explicitly supplied astronomical inputs."""
    if not isinstance(inputs, dict) or set(inputs) != set(PLANETS):
        raise ValueError("inputs must contain exactly the seven classical planets.")
    for name, value in (("convention", convention), ("source_reference", source_reference),
                        ("motion_source_reference", motion_source_reference)):
        if value is not None and (not isinstance(value, str) or not value.strip()):
            raise ValueError(f"{name} must be a non-empty string when supplied.")
    if not motion_source_reference:
        raise ValueError("motion_source_reference is required for supplied ephemeris inputs.")
    details = {planet: calculate_cheshta_bala(planet, **inputs[planet]) for planet in PLANETS}
    return {
        "component": "Cheshta Bala", "unit": "virupa",
        "convention": convention.strip(), "source_reference": source_reference.strip(),
        "motion_source_reference": motion_source_reference.strip(),
        "planets": {planet: details[planet]["virupas"] for planet in PLANETS},
        "details": details, "formula_implemented": True,
        "ephemeris_positions_calculated_here": False,
        "independent_fixture_validation": "pending_external_fixture_review",
        "limitations": [
            "Mean/true longitudes, Shighrocca, Ayana Bala and Paksha Bala are supplied inputs.",
            "Independent external numerical fixtures and source review remain required for release acceptance.",
        ],
    }
