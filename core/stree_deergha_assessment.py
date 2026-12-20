"""Stree Deergha Porutham from validated sidereal birth Nakshatras.

Primary rule: inclusive count from bride's star to groom's; 14–27 agrees.
The 8–13 partial band is shown as a reported regional/textual variant.
"""
from core.horoscope_matching import extract_chart_profile

def assess_stree_deergha_pair(bride_chart, groom_chart):
    bride = extract_chart_profile(bride_chart, "bride")
    groom = extract_chart_profile(groom_chart, "groom")
    count = ((groom["nakshatra_index"] - bride["nakshatra_index"]) % 27) + 1
    if count >= 14:
        status = "favourable"
        interpretation = "Count is beyond the 13th star under the selected Kalaprakasika-based rule."
    elif count >= 8:
        status = "partial"
        interpretation = "Count is below the primary threshold but meets a reported variant accepting counts beyond the 7th."
    else:
        status = "not_met"
        interpretation = "Count does not meet the primary threshold or the reported beyond-the-7th variant."
    return {
        "system": "Stree Deergha Porutham",
        "convention": "Inclusive forward count from bride's birth Nakshatra to groom's; primary rule requires count greater than 13 (14–27).",
        "bride_nakshatra": bride["nakshatra"],
        "groom_nakshatra": groom["nakshatra"],
        "count_bride_to_groom": count,
        "status": status,
        "primary_rule_met": count >= 14,
        "reported_variant_met": count >= 8,
        "interpretation": interpretation,
        "limitations": [
            "Some traditions use a lower threshold or graded bands; this report displays the beyond-13 primary rule and the beyond-7 variant separately.",
            "This is a traditional cultural indicator, not a prediction of health, longevity, welfare or relationship success.",
            "No exceptions or cancellations are automatically applied; consult the family's chosen Panchanga tradition.",
        ],
    }
