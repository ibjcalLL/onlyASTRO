"""Jaimini rashi-based calculations for JyotiSangam.

Implements the seven/eight Chara Karaka ranking, Jaimini sign aspects,
argala/virodhargala and a transparent Chara Dasha sequence generator.
These are calculation primitives; interpretive rules vary by lineage.
"""
from __future__ import annotations

from math import isfinite

SIGNS = ("Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
         "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces")
MOVABLE = {0, 3, 6, 9}
FIXED = {1, 4, 7, 10}
DUAL = {2, 5, 8, 11}
CLASSICAL = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")


def _longitude(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("Longitude must be numeric.")
    value = float(value)
    if not isfinite(value):
        raise ValueError("Longitude must be finite.")
    return value % 360.0


def _integer(value, name, minimum=None, maximum=None):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer.")
    if minimum is not None and value < minimum:
        raise ValueError(f"{name} must be at least {minimum}.")
    if maximum is not None and value > maximum:
        raise ValueError(f"{name} must be at most {maximum}.")
    return value


def sign_index(longitude):
    return int(_longitude(longitude) // 30.0)


def sign_aspects(source_sign):
    """Return Jaimini rashi aspects: movable→fixed, fixed→movable, dual↔dual.

    Adjacent signs are excluded for movable/fixed aspect pairs.
    """
    source = _integer(source_sign, "source_sign", 0, 11)
    if source in MOVABLE:
        targets = FIXED - {(source + 11) % 12, (source + 1) % 12}
    elif source in FIXED:
        targets = MOVABLE - {(source + 11) % 12, (source + 1) % 12}
    else:
        targets = DUAL - {source}
    return tuple(sorted(targets))


def chara_karakas(positions, include_rahu=True):
    """Rank a complete seven- or eight-planet set by within-sign degrees.

    A complete set is mandatory: partial input cannot safely assign ordered
    karaka roles. Rahu uses reverse within-sign longitude in the eight-karaka
    option. Ties use stable classical order and are disclosed in each result.
    """
    if not isinstance(include_rahu, bool):
        raise TypeError("include_rahu must be a boolean.")
    names = list(CLASSICAL) + (["Rahu"] if include_rahu else [])
    missing = [name for name in names if name not in positions]
    if missing:
        raise ValueError("Missing required Jaimini positions: " + ", ".join(missing))

    rows = []
    for order, name in enumerate(names):
        lon = _longitude(positions[name])
        degree = lon % 30.0
        if name == "Rahu":
            degree = (30.0 - degree) % 30.0
        rows.append({"planet": name, "longitude": lon,
                     "sign": SIGNS[int(lon // 30)],
                     "degree_in_sign": degree, "_order": order})

    rows.sort(key=lambda row: (-row["degree_in_sign"], row["_order"]))
    roles = (("Atmakaraka", "Amatyakaraka", "Bhratrikaraka", "Matrikaraka",
              "Putrakaraka", "Gnatikaraka", "Darakaraka", "PitruKaraka")
             if include_rahu else
             ("Atmakaraka", "Amatyakaraka", "Bhratrikaraka", "Matrikaraka",
              "Putrakaraka", "Gnatikaraka", "Darakaraka"))
    for row, role in zip(rows, roles):
        row["karaka"] = role
        row["tie_break_order"] = row.pop("_order")
    return rows


def argala_from_sign(positions, target_sign):
    """Return occupancy-based primary argala and virodhargala sign counts.

    Primary intervention signs are 2nd, 4th, 11th and 5th from target;
    obstruction signs are 12th, 10th, 3rd and 9th respectively.
    """
    if not isinstance(positions, dict):
        raise TypeError("positions must be a mapping.")
    target = _integer(target_sign, "target_sign", 0, 11)
    occupied = {}
    for planet, longitude in positions.items():
        occupied.setdefault(sign_index(longitude), []).append(planet)
    pairs = ((1, 11), (3, 9), (10, 2), (4, 8))
    details = []
    for intervention, obstruction in pairs:
        a = (target + intervention) % 12
        b = (target + obstruction) % 12
        details.append({
            "argala_sign": SIGNS[a], "argala_planets": occupied.get(a, []),
            "obstruction_sign": SIGNS[b], "obstruction_planets": occupied.get(b, []),
            "net_count": len(occupied.get(a, [])) - len(occupied.get(b, [])),
        })
    return details


def chara_dasha_sequence(ascendant_longitude, positions, start_year=0,
                         count=12, years_per_sign=1, start_date=None):
    """Generate one documented Chara Dasha convention.

    Direction follows the stated odd/even sign rule. Durations count sign to
    sign-lord inclusively, with same-sign lordship treated as twelve years.
    This is one common convention; alternative Jaimini lineages differ.
    """
    _integer(start_year, "start_year", minimum=0)
    _integer(count, "count", minimum=1, maximum=120)
    _integer(years_per_sign, "years_per_sign", minimum=1)
    lords = ("Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury",
             "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter")
    asc = sign_index(ascendant_longitude)
    direction = 1 if asc % 2 == 0 else -1
    sequence = []
    elapsed_years = 0
    if start_date is not None:
        from datetime import date, datetime, timedelta
        if isinstance(start_date, str):
            try:
                anchor = date.fromisoformat(start_date)
            except ValueError as exc:
                raise ValueError("start_date must be an ISO calendar date (YYYY-MM-DD).") from exc
        elif isinstance(start_date, datetime):
            anchor = start_date.date()
        elif isinstance(start_date, date):
            anchor = start_date
        else:
            raise TypeError("start_date must be a date, datetime or ISO date string.")
    else:
        anchor = None
    for offset in range(count):
        idx = (asc + direction * (start_year + offset)) % 12
        lord = lords[idx]
        if lord not in positions:
            duration = years_per_sign
            lord_sign = None
        else:
            lord_sign = sign_index(positions[lord])
            distance = ((lord_sign - idx) * direction) % 12
            duration = 12 if distance == 0 else distance + 1
        period_start = elapsed_years
        period_end = period_start + duration
        period = {"sign": SIGNS[idx], "sign_index": idx,
                  "sign_lord": lord,
                  "lord_sign": SIGNS[lord_sign] if lord_sign is not None else None,
                  "duration_years": duration,
                  "period_start_year": period_start,
                  "period_end_year": period_end}
        if anchor is not None:
            period_start_date = anchor + timedelta(days=round(period_start * 365.2425))
            period_end_date = anchor + timedelta(days=round(period_end * 365.2425))
            period["start_date"] = period_start_date.isoformat()
            period["end_date"] = period_end_date.isoformat()
        sequence.append(period)
        elapsed_years = period_end
    return {"system": "Jaimini Chara Dasha",
            "direction": "forward" if direction == 1 else "reverse",
            "periods": sequence,
            "total_duration_years": elapsed_years,
            "timeline_note": "Period years are cumulative offsets from the beginning of this generated sequence, not calendar dates or a birth-age anchor.",
            "method_note": "One commonly used odd/even-sign Chara Dasha convention; lineage variants exist.",
            "calendar_anchor": anchor.isoformat() if anchor is not None else None,
            "year_length_days": 365.2425 if anchor is not None else None}


JAIMINI_SIGN_LORDS = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury",
    "Cancer": "Moon", "Leo": "Sun", "Virgo": "Mercury",
    "Libra": "Venus", "Scorpio": "Mars", "Sagittarius": "Jupiter",
    "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter",
}


def arudha_padas(planetary_longitudes, *, sign_lords=None):
    """Calculate A1–A12 Arudha Padas using one documented sign-lord scheme.

    For each house sign, count inclusively to its lord's sign and project the
    same count from the lord. If the projected pada is the source sign or its
    seventh, apply the common tenth-from-projection exception. Scorpio/Mars
    and Aquarius/Saturn are the default single-lord conventions; callers may
    supply an explicit alternative map for a different lineage.
    """
    if not isinstance(planetary_longitudes, dict):
        raise TypeError("planetary_longitudes must be a mapping.")
    rulers = dict(JAIMINI_SIGN_LORDS if sign_lords is None else sign_lords)
    if set(rulers) != set(SIGNS):
        raise ValueError("sign_lords must define exactly all twelve zodiac signs.")
    for sign_name, lord in rulers.items():
        if not isinstance(lord, str) or not lord:
            raise TypeError("Every sign lord must be a non-empty planet name.")
        if lord not in planetary_longitudes:
            raise ValueError("Missing longitude for sign lord: " + lord)

    results = []
    for house_sign, sign_name in enumerate(SIGNS):
        lord = rulers[sign_name]
        lord_sign = sign_index(planetary_longitudes[lord])
        distance = (lord_sign - house_sign) % 12 + 1
        raw_pada = (lord_sign + distance - 1) % 12
        exception = raw_pada in (house_sign, (house_sign + 6) % 12)
        pada = (raw_pada + 9) % 12 if exception else raw_pada
        results.append({
            "house": house_sign + 1,
            "house_sign": sign_name,
            "sign_lord": lord,
            "lord_sign": SIGNS[lord_sign],
            "inclusive_count": distance,
            "raw_arudha_sign": SIGNS[raw_pada],
            "arudha_sign": SIGNS[pada],
            "exception_applied": exception,
        })
    return {
        "padas": results,
        "method": "Inclusive sign count from house to sign lord, projected from lord; same/seventh projection shifted to tenth.",
        "sign_lord_convention": "Scorpio=Mars; Aquarius=Saturn unless an explicit map is supplied.",
        "limitations": ["Jaimini Arudha conventions and dual rulership choices vary by lineage."],
    }


def calculate_jaimini_layer(positions, ascendant_longitude, *, dasha_start_date=None,
                            dasha_count=12):
    """Return core Jaimini sign-based layers with explicit method labels."""
    karakas7 = chara_karakas(positions, include_rahu=False)
    karakas8 = chara_karakas(positions, include_rahu=True)
    asc_sign = sign_index(ascendant_longitude)
    aspects = []
    for source in range(12):
        for target in sign_aspects(source):
            aspects.append({"from_sign": SIGNS[source], "to_sign": SIGNS[target]})
    return {
        "chara_karakas_7": karakas7,
        "chara_karakas_8": karakas8,
        "rashi_aspects": aspects,
        "ascendant_argala": argala_from_sign(positions, asc_sign),
        "arudha_padas": arudha_padas(positions),
        "chara_dasha": chara_dasha_sequence(
            ascendant_longitude, positions, count=dasha_count,
            start_date=dasha_start_date
        ),
        "method": "Jaimini rashi drishti, 7/8 Chara Karaka and one stated Chara Dasha convention.",
        "limitations": ["Jaimini schools differ on Rahu inclusion, karaka tie handling and Chara Dasha direction/duration.",
                        "This layer does not claim to implement every Jaimini sutra or a single universally accepted interpretation."]
    }

                            dasha_count=12):
    """Return core Jaimini sign-based layers with explicit method labels."""
    karakas7 = chara_karakas(positions, include_rahu=False)
    karakas8 = chara_karakas(positions, include_rahu=True)
    asc_sign = sign_index(ascendant_longitude)
    aspects = []
    for source in range(12):
        for target in sign_aspects(source):
            aspects.append({"from_sign": SIGNS[source], "to_sign": SIGNS[target]})
    return {
        "chara_karakas_7": karakas7,
        "chara_karakas_8": karakas8,
        "rashi_aspects": aspects,
        "ascendant_argala": argala_from_sign(positions, asc_sign),
        "chara_dasha": chara_dasha_sequence(
            ascendant_longitude, positions, count=dasha_count,
            start_date=dasha_start_date
        ),
        "method": "Jaimini rashi drishti, 7/8 Chara Karaka and one stated Chara Dasha convention.",
        "limitations": ["Jaimini schools differ on Rahu inclusion, karaka tie handling and Chara Dasha direction/duration.",
                        "This layer does not claim to implement every Jaimini sutra or a single universally accepted interpretation."]
    }
