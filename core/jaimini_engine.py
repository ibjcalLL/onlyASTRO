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


def sign_index(longitude):
    return int(_longitude(longitude) // 30.0)


def sign_aspects(source_sign):
    """Return Jaimini rashi aspects: movable→fixed, fixed→movable, dual↔dual.

    Adjacent signs are excluded for movable/fixed aspect pairs.
    """
    source = int(source_sign) % 12
    if source in MOVABLE:
        targets = FIXED - {(source + 11) % 12, (source + 1) % 12}
    elif source in FIXED:
        targets = MOVABLE - {(source + 11) % 12, (source + 1) % 12}
    else:
        targets = DUAL - {source}
    return tuple(sorted(targets))


def chara_karakas(positions, include_rahu=True):
    """Rank Chara Karakas by within-sign degrees; Rahu uses reverse longitude.

    Seven-karaka scheme omits Rahu; eight-karaka scheme includes it. Ketu and
    outer planets are not included. Ties are resolved by stable classical order.
    """
    names = list(CLASSICAL) + (["Rahu"] if include_rahu else [])
    rows = []
    for order, name in enumerate(names):
        if name not in positions:
            continue
        lon = _longitude(positions[name])
        degree = lon % 30.0
        if name == "Rahu":
            degree = 30.0 - degree
            if degree >= 30.0:
                degree = 0.0
        rows.append({"planet": name, "longitude": lon, "sign": SIGNS[int(lon // 30)],
                     "degree_in_sign": degree, "_order": order})
    rows.sort(key=lambda row: (-row["degree_in_sign"], row["_order"]))
    roles = (("Atmakaraka", "Amatyakaraka", "Bhratrikaraka", "Matrikaraka",
              "Putrakaraka", "Gnatikaraka", "Darakaraka", "PitruKaraka")
             if include_rahu else
             ("Atmakaraka", "Amatyakaraka", "Bhratrikaraka", "Matrikaraka",
              "Putrakaraka", "Gnatikaraka", "Darakaraka"))
    for row, role in zip(rows, roles):
        row["karaka"] = role
        row.pop("_order", None)
    return rows


def argala_from_sign(positions, target_sign):
    """Return occupancy-based primary argala and virodhargala sign counts.

    Primary intervention signs are 2nd, 4th, 11th and 5th from target;
    obstruction signs are 12th, 10th, 3rd and 9th respectively.
    """
    target = int(target_sign) % 12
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
                         count=12, years_per_sign=1):
    """Generate a documented sign-period sequence and duration skeleton.

    Direction is selected from the conventional odd/even sign rule; each sign's
    duration is computed by counting from it to its lord's sign, with the
    traditional exception adjustment. This is one common Chara Dasha convention;
    alternative Jaimini lineages use different direction/duration rules.
    """
    if not 1 <= int(count) <= 120:
        raise ValueError("count must be between 1 and 120.")
    if int(years_per_sign) != years_per_sign or years_per_sign < 1:
        raise ValueError("years_per_sign must be a positive integer.")
    lords = ("Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury",
             "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter")
    asc = sign_index(ascendant_longitude)
    direction = 1 if asc % 2 == 0 else -1
    sequence = []
    for offset in range(int(count)):
        idx = (asc + direction * (int(start_year) + offset)) % 12
        lord = lords[idx]
        if lord not in positions:
            duration = int(years_per_sign)
            lord_sign = None
        else:
            lord_sign = sign_index(positions[lord])
            distance = ((lord_sign - idx) * direction) % 12
            # Count sign-to-lord inclusively; same-sign lordship is the 12-year case.
            duration = 12 if distance == 0 else distance + 1
        sequence.append({"sign": SIGNS[idx], "sign_index": idx,
                         "sign_lord": lord, "lord_sign": SIGNS[lord_sign] if lord_sign is not None else None,
                         "duration_years": duration})
    return {"system": "Jaimini Chara Dasha", "direction": "forward" if direction == 1 else "reverse",
            "periods": sequence,
            "method_note": "One commonly used odd/even-sign Chara Dasha convention; lineage variants exist."}


def calculate_jaimini_layer(positions, ascendant_longitude):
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
        "chara_dasha": chara_dasha_sequence(ascendant_longitude, positions),
        "method": "Jaimini rashi drishti, 7/8 Chara Karaka and one stated Chara Dasha convention.",
        "limitations": ["Jaimini schools differ on Rahu inclusion, karaka tie handling and Chara Dasha direction/duration.",
                        "This layer does not claim to implement every Jaimini sutra or a single universally accepted interpretation."]
    }
