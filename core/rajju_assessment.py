"""Rajju Porutham assessment using documented South Indian star groups.

The default table follows B.V. Raman's Muhurta (Electional Astrology) and
Chilakamarthi Panchangam groupings. A same-group result is a traditional
matching flag, not a prediction of death, illness, fertility or relationship
outcome. Alternative Rajju schemes exist and should be reviewed by lineage.
"""
from core.horoscope_matching import extract_chart_profile

RAJJU_BY_NAKSHATRA = {
    # Pada / feet
    **dict.fromkeys(("Ashwini", "Ashlesha", "Magha", "Jyeshtha", "Mula", "Revati"), "Pada"),
    # Kati / waist or thigh
    **dict.fromkeys(("Bharani", "Pushya", "Purva Phalguni", "Anuradha",
                     "Purva Ashadha", "Uttara Bhadrapada"), "Kati"),
    # Nabhi / navel
    **dict.fromkeys(("Krittika", "Punarvasu", "Uttara Phalguni", "Vishakha",
                     "Uttara Ashadha", "Purva Bhadrapada"), "Nabhi"),
    # Kantha / neck
    **dict.fromkeys(("Rohini", "Ardra", "Hasta", "Swati", "Shravana",
                     "Shatabhisha"), "Kantha"),
    # Sira / head
    **dict.fromkeys(("Mrigashira", "Chitra", "Dhanishta"), "Sira"),
}

RAJJU_BODY_PART = {
    "Pada": "feet",
    "Kati": "waist / thigh",
    "Nabhi": "navel",
    "Kantha": "neck",
    "Sira": "head",
}


def assess_rajju_pair(bride_chart, groom_chart):
    """Compare the validated birth Nakshatras; no directional scoring is used."""
    bride = extract_chart_profile(bride_chart, "bride")
    groom = extract_chart_profile(groom_chart, "groom")
    bride_star = bride["nakshatra"]
    groom_star = groom["nakshatra"]
    bride_rajju = RAJJU_BY_NAKSHATRA.get(bride_star)
    groom_rajju = RAJJU_BY_NAKSHATRA.get(groom_star)
    if bride_rajju is None or groom_rajju is None:
        raise ValueError("A birth Nakshatra is not covered by the selected Rajju table.")
    same = bride_rajju == groom_rajju
    return {
        "system": "Rajju Porutham",
        "convention": "B.V. Raman / Chilakamarthi five-group Rajju table",
        "bride": {"nakshatra": bride_star, "rajju": bride_rajju,
                  "body_part": RAJJU_BODY_PART[bride_rajju]},
        "groom": {"nakshatra": groom_star, "rajju": groom_rajju,
                  "body_part": RAJJU_BODY_PART[groom_rajju]},
        "same_rajju": same,
        "traditional_agreement": not same,
        "interpretation": (
            "Both birth stars fall in the same Rajju group under this table; "
            "traditional Rajju agreement is absent."
            if same else
            "The birth stars fall in different Rajju groups under this table; "
            "traditional Rajju agreement is present."
        ),
        "limitations": [
            "Rajju is a South Indian Porutham check and is not part of the 36-point Ashtakoota total.",
            "Nakshatra groupings and exception rules vary across regional and textual traditions.",
            "This result is a traditional classification only; it does not predict mortality, illness, fertility, poverty or relationship outcomes.",
            "Review the complete charts and the family's chosen tradition; do not reject a match from this single check.",
        ],
    }
