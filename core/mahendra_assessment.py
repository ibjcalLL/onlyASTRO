"""Mahendra Porutham assessment from validated sidereal birth Nakshatras.

The selected convention counts inclusively from the bride birth star to the
groom birth star. Traditional lists and direction conventions can vary.
"""
from core.horoscope_matching import extract_chart_profile

MAHENDRA_FAVOURABLE_COUNTS = frozenset((4, 7, 10, 13, 16, 19, 22, 25))


def assess_mahendra_pair(bride_chart, groom_chart):
    """Assess the traditional Mahendra star-count rule without a marriage verdict."""
    bride = extract_chart_profile(bride_chart, "bride")
    groom = extract_chart_profile(groom_chart, "groom")
    count = ((groom["nakshatra_index"] - bride["nakshatra_index"]) % 27) + 1
    favourable = count in MAHENDRA_FAVOURABLE_COUNTS
    return {
        "system": "Mahendra Porutham",
        "convention": "Inclusive count from bride birth Nakshatra to groom birth Nakshatra; favourable counts 4, 7, 10, 13, 16, 19, 22 and 25.",
        "bride_nakshatra": bride["nakshatra"],
        "groom_nakshatra": groom["nakshatra"],
        "count_bride_to_groom": count,
        "favourable_count": favourable,
        "interpretation": (
            "Count falls in the selected traditional Mahendra set."
            if favourable else
            "Count does not fall in the selected traditional Mahendra set."
        ),
        "limitations": [
            "Some regional and textual traditions differ in counting direction or application; verify the family chosen Panchanga convention.",
            "This is a single traditional Porutham indicator, not a compatibility verdict or prediction of progeny, prosperity or relationship outcomes.",
            "No exception, cancellation or weighting is applied automatically.",
        ],
    }
