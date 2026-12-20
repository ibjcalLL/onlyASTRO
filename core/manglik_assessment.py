"""Transparent Manglik / Kuja placement assessment for matching.

This is a placement checklist under one stated whole-sign convention, not a
universal dosha verdict. Regional and lineage rules differ; cancellation and
exception rules are disclosed for qualified review rather than auto-applied.
"""
import math

SIGNS = (
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
)
TRADITIONAL_MARS_HOUSES = (1, 2, 4, 7, 8, 12)


def _longitude(value, label):
    if isinstance(value, bool):
        raise ValueError(f"{label} longitude is invalid.")
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} longitude is missing or invalid.") from exc
    if not math.isfinite(result) or not 0 <= result < 360:
        raise ValueError(f"{label} longitude must be in the range 0–360.")
    return result


def _house(planet_longitude, reference_longitude):
    return (int(planet_longitude // 30) - int(reference_longitude // 30)) % 12 + 1


def _sign(longitude):
    return SIGNS[int(longitude // 30)]


def assess_manglik_chart(chart, role="person"):
    """Assess Mars houses from Lagna, Moon and Venus using whole-sign houses."""
    if not isinstance(chart, dict):
        raise ValueError(f"The {role}'s chart is missing or invalid.")
    asc = _longitude(chart.get("ascendant"), f"{role} ascendant")
    systems = chart.get("systems") or {}
    vedic = systems.get("Vedic (Sidereal)") or {}
    positions = vedic.get("positions") or chart.get("positions")
    if not isinstance(positions, dict):
        raise ValueError(f"The {role}'s sidereal planetary positions are missing.")
    mars = _longitude(positions.get("Mars"), f"{role} Mars")
    references = [("Lagna", asc)]
    for label, planet in (("Moon", "Moon"), ("Venus", "Venus")):
        if planet in positions:
            references.append((label, _longitude(positions[planet], f"{role} {planet}")))
    placements = []
    for label, reference in references:
        house = _house(mars, reference)
        placements.append({
            "reference": label,
            "reference_sign": _sign(reference),
            "mars_sign": _sign(mars),
            "house": house,
            "flagged_house": house in TRADITIONAL_MARS_HOUSES,
            "rule": "Mars in houses 1, 2, 4, 7, 8 or 12" if label == "Lagna"
                    else "Supplementary reference; lineage rules vary",
        })
    lagna_flag = placements[0]["flagged_house"]
    flagged = [item["reference"] for item in placements if item["flagged_house"]]
    mars_sign = _sign(mars)
    dignity_notes = []
    if mars_sign in ("Aries", "Scorpio"):
        dignity_notes.append("Mars occupies its own sign.")
    if mars_sign == "Capricorn":
        dignity_notes.append("Mars occupies its traditional exaltation sign.")
    return {
        "role": role,
        "mars_longitude": round(mars, 6),
        "mars_sign": mars_sign,
        "placements": placements,
        "lagna_manglik_indication": lagna_flag,
        "flagged_references": flagged,
        "dignity_observations": dignity_notes,
        "method": "Whole-sign house count from sidereal Lagna, Moon and Venus; traditional Mars houses 1, 2, 4, 7 and 8, 12.",
        "limitations": [
            "Manglik / Kuja rules differ by region, text and lineage; some traditions omit the 2nd house or use different reference charts.",
            "This checklist does not calculate a definitive cancellation, mitigation or marriage verdict.",
            "Mars dignity is shown as an observation only and does not automatically cancel a traditional indication.",
            "Navamsa, aspects, conjunctions, planetary strength and lineage-specific exceptions require a separate reviewed analysis.",
        ],
    }


def compare_manglik_charts(bride_chart, groom_chart):
    """Return separate chart assessments without converting them to a verdict."""
    bride = assess_manglik_chart(bride_chart, "bride")
    groom = assess_manglik_chart(groom_chart, "groom")
    return {
        "system": "Manglik / Kuja placement assessment",
        "bride": bride,
        "groom": groom,
        "both_lagna_flagged": bool(
            bride["lagna_manglik_indication"] and groom["lagna_manglik_indication"]
        ),
        "one_lagna_flagged": bool(
            bride["lagna_manglik_indication"] != groom["lagna_manglik_indication"]
        ),
        "note": "The comparison reports traditional placements only. It is not a compatibility verdict and does not establish cancellation or harm.",
    }
