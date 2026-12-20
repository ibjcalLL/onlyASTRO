"""Transparent seventh-house and Navamsa comparison for horoscope matching.

Reports chart factors and placements without a composite compatibility score or
relationship-outcome prediction. Whole-sign houses and the app's D9 mapping
convention are stated explicitly.
"""
import math

from core.horoscope_matching import extract_chart_profile
from core.divisional_charts import divisional_sign

SIGN_LORD = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury",
    "Cancer": "Moon", "Leo": "Sun", "Virgo": "Mercury",
    "Libra": "Venus", "Scorpio": "Mars", "Sagittarius": "Jupiter",
    "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter",
}
SIGNS = ("Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
         "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces")
CLASSICAL = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")


def _chart_layer(chart, role):
    profile = extract_chart_profile(chart, role)
    asc_lon = chart.get("ascendant")
    if isinstance(asc_lon, bool) or not isinstance(asc_lon, (int, float)):
        raise ValueError(f"The {role}'s chart is missing its numeric sidereal ascendant longitude.")
    asc_lon = float(asc_lon)
    if not math.isfinite(asc_lon) or not 0 <= asc_lon < 360:
        raise ValueError(f"The {role}'s sidereal ascendant longitude is invalid.")
    vedic = (chart.get("systems") or {}).get("Vedic (Sidereal)") or chart.get("Vedic (Sidereal)")
    positions = vedic.get("positions") if isinstance(vedic, dict) else None
    if not isinstance(positions, dict):
        raise ValueError(f"The {role}'s sidereal planetary positions are missing.")
    for planet in CLASSICAL:
        value = positions.get(planet)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            raise ValueError(f"The {role}'s chart has an invalid {planet} longitude.")
    varga = (chart.get("systems") or {}).get("Vedic Divisional Charts")
    d9 = varga.get("charts", {}).get("D9") if isinstance(varga, dict) else None
    if not isinstance(d9, dict) or any(p not in d9 or d9[p] not in SIGNS for p in CLASSICAL):
        raise ValueError(f"The {role}'s chart is missing validated D9 planetary sign placements.")
    asc_sign = SIGNS[int(asc_lon // 30)]
    d9_asc = divisional_sign(asc_lon, 9)
    def layer(sign_of, asc):
        asc_idx = SIGNS.index(asc)
        seventh_sign = SIGNS[(asc_idx + 6) % 12]
        lord = SIGN_LORD[seventh_sign]
        lord_sign = sign_of.get(lord)
        if lord_sign not in SIGNS:
            raise ValueError(f"The {role}'s seventh-house lord {lord} is missing.")
        occupants = [p for p, s in sign_of.items() if s == seventh_sign]
        venus_sign, jupiter_sign = sign_of["Venus"], sign_of["Jupiter"]
        return {
            "ascendant": asc,
            "seventh_house_sign": seventh_sign,
            "seventh_house_lord": lord,
            "seventh_lord_sign": lord_sign,
            "seventh_lord_house_from_ascendant": (SIGNS.index(lord_sign) - asc_idx) % 12 + 1,
            "seventh_house_occupants": occupants,
            "venus": {"sign": venus_sign, "house": (SIGNS.index(venus_sign) - asc_idx) % 12 + 1},
            "jupiter": {"sign": jupiter_sign, "house": (SIGNS.index(jupiter_sign) - asc_idx) % 12 + 1},
        }
    d1_signs = {p: SIGNS[int(float(positions[p]) % 360 // 30)] for p in CLASSICAL}
    d9_signs = {p: d9[p] for p in CLASSICAL}
    return {
        "role": role,
        "d1": layer(d1_signs, asc_sign),
        "d9": layer(d9_signs, d9_asc),
        "d9_ascendant": d9_asc,
    }


def assess_seventh_house_navamsa_pair(bride_chart, groom_chart):
    """Compare D1 seventh-house and D9 factors for both validated charts."""
    bride = _chart_layer(bride_chart, "bride")
    groom = _chart_layer(groom_chart, "groom")
    return {
        "system": "Seventh-house and Navamsa comparison",
        "convention": "Whole-sign D1 houses from sidereal Lagna; D9 signs and D9 Lagna use core.divisional_charts.divisional_sign D9 mapping.",
        "bride": bride,
        "groom": groom,
        "comparison": {
            "d1_seventh_lord_same_sign": bride["d1"]["seventh_lord_sign"] == groom["d1"]["seventh_lord_sign"],
            "d9_seventh_lord_same_sign": bride["d9"]["seventh_lord_sign"] == groom["d9"]["seventh_lord_sign"],
            "d1_seventh_sign_same": bride["d1"]["seventh_house_sign"] == groom["d1"]["seventh_house_sign"],
            "d9_seventh_sign_same": bride["d9"]["seventh_house_sign"] == groom["d9"]["seventh_house_sign"],
        },
        "limitations": [
            "This is a descriptive placement comparison, not a compatibility score or marriage verdict.",
            "Whole-sign houses are used; Bhava Chalit or Sripati house cusps are not applied.",
            "Planetary aspects, conjunction strength, combustion, retrogression, Shadbala, Ashtakavarga, Upapada Lagna and lineage-specific cancellation rules are not assessed here.",
            "D9 ascendant is derived from the existing D9 sign mapping and is sensitive to birth-time accuracy.",
            "Venus and Jupiter are displayed as traditional relationship significators, not interpreted as deterministic gender-specific outcomes.",
        ],
    }
