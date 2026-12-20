"""Drekkana Bala subcomponent with an explicit classical gender convention.

This module implements the common Parashari allocation: male planets in the
first drekkana, female planets in the second, and neuter planets in the third.
Each qualifying placement receives 15 virupas. Textual lineages may vary;
callers should retain the convention label with any report.
"""
from math import isfinite

PLANET_GENDER = {
    "Sun": "male",
    "Moon": "female",
    "Mars": "male",
    "Mercury": "neuter",
    "Jupiter": "male",
    "Venus": "female",
    "Saturn": "neuter",
}
GENDER_DREKKANA = {"male": 0, "female": 1, "neuter": 2}


def calculate_drekkana_bala(planetary_longitudes):
    """Return Drekkana Bala for the seven classical planets.

    Longitudes are sidereal degrees in [0, 360). Each 30-degree sign is
    divided into three 10-degree drekkanas, indexed 0, 1, 2. The planet
    receives 15 virupas when its drekkana matches the assigned gender slot.
    """
    if not isinstance(planetary_longitudes, dict):
        raise TypeError("planetary_longitudes must be a mapping.")
    missing = sorted(set(PLANET_GENDER) - set(planetary_longitudes))
    extra = sorted(set(planetary_longitudes) - set(PLANET_GENDER))
    if missing or extra:
        parts = []
        if missing:
            parts.append("missing planets: " + ", ".join(missing))
        if extra:
            parts.append("unsupported planets: " + ", ".join(extra))
        raise ValueError("; ".join(parts))

    result = {}
    for planet, gender in PLANET_GENDER.items():
        value = planetary_longitudes[planet]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{planet} longitude must be numeric degrees.")
        longitude = float(value)
        if not isfinite(longitude):
            raise ValueError(f"{planet} longitude must be finite.")
        normalized = longitude % 360.0
        sign_index = int(normalized // 30.0)
        degree_in_sign = normalized % 30.0
        drekkana_index = min(2, int(degree_in_sign // 10.0))
        expected = GENDER_DREKKANA[gender]
        virupas = 15.0 if drekkana_index == expected else 0.0
        result[planet] = {
            "sign_index": sign_index,
            "degree_in_sign": round(degree_in_sign, 8),
            "drekkana_index": drekkana_index + 1,
            "planet_gender": gender,
            "qualifying_drekkana": expected + 1,
            "virupas": virupas,
            "rupas": round(virupas / 60.0, 4),
            "method": "first_male_second_female_third_neuter",
        }
    return {
        "component": "Drekkana Bala",
        "unit": "virupa (60 virupas = 1 rupa)",
        "planets": result,
        "status": "component_only",
        "convention_note": (
            "Uses the common Parashari gender allocation: male planets in "
            "the first drekkana, female planets in the second, and neuter "
            "planets in the third. Other textual or lineage conventions may vary."
        ),
    }
