"""Validated descriptive D1 seventh-house and D9 Navamsa comparison."""
import math

from core.divisional_charts import SIGNS, divisional_sign
from core.horoscope_matching import extract_chart_profile

SIGN_LORD = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury",
    "Cancer": "Moon", "Leo": "Sun", "Virgo": "Mercury",
    "Libra": "Venus", "Scorpio": "Mars", "Sagittarius": "Jupiter",
    "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter",
}
CLASSICAL = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")


def _chart_layer(chart, role):
    extract_chart_profile(chart, role)
    asc_lon = chart.get("ascendant")
    if isinstance(asc_lon, bool) or not isinstance(asc_lon, (int, float)):
        raise ValueError(f"The {role}'s chart is missing its numeric sidereal ascendant longitude.")
    asc_lon = float(asc_lon)
    if not math.isfinite(asc_lon) or not 0 <= asc_lon < 360:
        raise ValueError(f"The {role}'s sidereal ascendant longitude is invalid.")

    systems = chart.get("systems") or {}
    sidereal = systems.get("Vedic (Sidereal)") or chart.get("Vedic (Sidereal)") or {}
    positions = sidereal.get("positions") if isinstance(sidereal, dict) else None
    if not isinstance(positions, dict):
        positions = chart.get("positions")
    if not isinstance(positions, dict):
        raise ValueError(f"The {role}'s sidereal planetary positions are missing.")
    for planet in CLASSICAL:
        value = positions.get(planet)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            raise ValueError(f"The {role}'s chart has an invalid {planet} longitude.")

    navamsa = systems.get("Vedic Navamsa (D9)") or chart.get("Vedic Navamsa (D9)")
    d9 = navamsa.get("planetary_signs") if isinstance(navamsa, dict) else None
    if not isinstance(d9, dict) or any(d9.get(p) not in SIGNS for p in CLASSICAL):
        raise ValueError(f"The {role}'s chart is missing validated D9 planetary sign placements.")

    def layer(sign_of, asc_sign):
        asc_index = SIGNS.index(asc_sign)
        seventh_sign = SIGNS[(asc_index + 6) % 12]
        lord = SIGN_LORD[seventh_sign]
        lord_sign = sign_of.get(lord)
        if lord_sign not in SIGNS:
            raise ValueError(f"The {role}'s seventh-house lord {lord} is missing.")
        occupants = [planet for planet, sign in sign_of.items() if sign == seventh_sign]
        return {
            "ascendant": asc_sign,
            "seventh_house_sign": seventh_sign,
            "seventh_house_lord": lord,
            "seventh_lord_sign": lord_sign,
            "seventh_lord_house_from_ascendant": (SIGNS.index(lord_sign) - asc_index) % 12 + 1,
            "seventh_house_occupants": occupants,
            "venus": {"sign": sign_of["Venus"], "house": (SIGNS.index(sign_of["Venus"]) - asc_index) % 12 + 1},
            "jupiter": {"sign": sign_of["Jupiter"], "house": (SIGNS.index(sign_of["Jupiter"]) - asc_index) % 12 + 1},
        }

    d1_signs = {planet: SIGNS[int(float(positions[planet]) % 360 // 30)] for planet in CLASSICAL}
    d9_asc = divisional_sign(asc_lon, 9)
    return {
        "role": role,
        "d1": layer(d1_signs, SIGNS[int(asc_lon // 30)]),
        "d9": layer(d9, d9_asc),
        "d9_ascendant": d9_asc,
    }


def assess_seventh_house_navamsa_pair(bride_chart, groom_chart):
    """Compare D1 seventh-house and D9 placements without assigning a score."""
    bride = _chart_layer(bride_chart, "bride")
    groom = _chart_layer(groom_chart, "groom")
    return {
        "system": "Seventh-house and Navamsa comparison",
        "convention": "Whole-sign D1 houses from sidereal Lagna; D9 signs from the app's Vedic Navamsa (D9) engine and D9 Lagna from divisional_sign.",
        "bride": bride,
        "groom": groom,
        "comparison": {
            "d1_seventh_lord_same_sign": bride["d1"]["seventh_lord_sign"] == groom["d1"]["seventh_lord_sign"],
            "d9_seventh_lord_same_sign": bride["d9"]["seventh_lord_sign"] == groom["d9"]["seventh_lord_sign"],
            "d1_seventh_sign_same": bride["d1"]["seventh_house_sign"] == groom["d1"]["seventh_house_sign"],
            "d9_seventh_sign_same": bride["d9"]["seventh_house_sign"] == groom["d9"]["seventh_house_sign"],
        },
        "limitations": [
            "This is descriptive traditional chart information, not a compatibility score or marriage verdict.",
            "Whole-sign houses are used; Bhava Chalit or Sripati house cusps are not applied.",
            "Planetary aspects, conjunction strength, combustion, retrogression, Shadbala, Ashtakavarga, Upapada Lagna and lineage-specific cancellation rules are not assessed.",
            "D9 ascendant is birth-time sensitive; inaccurate birth time can change the Navamsa Lagna.",
            "Venus and Jupiter are shown as traditional significators without deterministic gender-specific outcomes.",
        ],
    }
