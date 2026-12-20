"""Vedha Porutham assessment using the Chilakamarthi / B.V. Raman list.

This convention includes twelve mutual pairs and the Mrigashira-Chitra-
Dhanishta triad. Some published calculators omit or narrow the triad; the
selected convention is stated in every result. This is a traditional
classification, not a prediction of relationship outcomes.
"""
from core.horoscope_matching import extract_chart_profile

VEDHA_PAIRS = (
    ("Ashwini", "Jyeshtha"),
    ("Bharani", "Anuradha"),
    ("Krittika", "Vishakha"),
    ("Rohini", "Swati"),
    ("Ardra", "Shravana"),
    ("Punarvasu", "Uttara Ashadha"),
    ("Pushya", "Purva Ashadha"),
    ("Ashlesha", "Mula"),
    ("Magha", "Revati"),
    ("Purva Phalguni", "Uttara Bhadrapada"),
    ("Uttara Phalguni", "Purva Bhadrapada"),
    ("Hasta", "Shatabhisha"),
)
VEDHA_TRIAD = ("Mrigashira", "Chitra", "Dhanishta")


def _find_vedha(bride_star, groom_star):
    for first, second in VEDHA_PAIRS:
        if {bride_star, groom_star} == {first, second}:
            return {"type": "mutual_pair", "stars": [first, second]}
    if bride_star != groom_star and bride_star in VEDHA_TRIAD and groom_star in VEDHA_TRIAD:
        return {"type": "triad", "stars": list(VEDHA_TRIAD)}
    return None


def assess_vedha_pair(bride_chart, groom_chart):
    """Compare validated birth Nakshatras using a mutual Vedha list."""
    bride = extract_chart_profile(bride_chart, "bride")
    groom = extract_chart_profile(groom_chart, "groom")
    bride_star, groom_star = bride["nakshatra"], groom["nakshatra"]
    vedha = _find_vedha(bride_star, groom_star)
    present = vedha is not None
    return {
        "system": "Vedha Porutham",
        "convention": "B.V. Raman / Chilakamarthi twelve-pair list plus Mrigashira-Chitra-Dhanishta mutual triad",
        "bride_nakshatra": bride_star,
        "groom_nakshatra": groom_star,
        "vedha_present": present,
        "obstructing_relation": vedha,
        "interpretation": (
            "The selected traditional Vedha list identifies an obstructing star relation."
            if not present else
            "No obstructing relation is identified by the selected traditional Vedha list."
        ),
        "limitations": [
            "Vedha is a South Indian Porutham classification and is not part of the 36-point Ashtakoota total.",
            "Some traditions or calculators differ on the Mrigashira-Chitra-Dhanishta triad; this result exposes the chosen convention.",
            "Traditional exception rules may consider Mahendra, Rashi-lord relations and other chart factors; they are not automatically applied here.",
            "This is not a scientifically validated predictor and must not be used alone to decide whether to marry.",
        ],
    }
