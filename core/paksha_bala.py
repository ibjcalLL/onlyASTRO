"""Convention-explicit Paksha Bala from geocentric Sun-Moon elongation.

The adopted linear 0..60 virupa scale is exposed in the result. Planetary
benefic/malefic classification is an explicit input; this module does not
infer temporary beneficence or conjunction-based status.
"""
from math import isfinite

PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")


def calculate_paksha_bala(elongation_degrees, benefic_by_planet, *, convention):
    """Calculate bright/dark-half strength from Moon-minus-Sun elongation.

    Bright-half strength = elongation / 3 virupas. Benefics receive that
    amount; malefics receive its complement to 60. Callers must supply the
    adopted benefic/malefic classification for each planet.
    """
    if isinstance(elongation_degrees, bool) or not isinstance(elongation_degrees, (int, float)):
        raise TypeError("elongation_degrees must be numeric.")
    elongation = float(elongation_degrees)
    if not isfinite(elongation):
        raise ValueError("elongation_degrees must be finite.")
    if not isinstance(benefic_by_planet, dict) or set(benefic_by_planet) != set(PLANETS):
        raise ValueError("benefic_by_planet must classify exactly the seven classical planets.")
    if any(type(value) is not bool for value in benefic_by_planet.values()):
        raise TypeError("Each benefic classification must be boolean.")
    if not isinstance(convention, str) or not convention.strip():
        raise ValueError("A named Paksha Bala convention is required.")
    elongation %= 360.0
    bright = min(elongation, 360.0 - elongation) / 3.0
    # The bright half is 0..180 degrees from conjunction; dark half is
    # 180..360. min() above would fold both halves, so retain phase explicitly.
    bright = elongation / 3.0 if elongation <= 180.0 else (360.0 - elongation) / 3.0
    result = {}
    for planet in PLANETS:
        value = bright if benefic_by_planet[planet] else 60.0 - bright
        result[planet] = {"virupas": round(value, 6), "rupas": round(value / 60.0, 6),
                          "classification": "benefic" if benefic_by_planet[planet] else "malefic"}
    return {"component": "Paksha Bala", "elongation_degrees": round(elongation, 8),
            "bright_half_strength_virupas": round(bright, 6),
            "convention": convention.strip(), "planets": result,
            "limitations": ["Benefic/malefic classification is caller-supplied.",
                            "The adopted linear phase rule requires independent textual convention review."]}
