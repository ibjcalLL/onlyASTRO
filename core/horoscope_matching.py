"""Horoscope matching validation and classical Ashtakoota scoring.

Scoring tables follow the Muhurta Chintamani-based table set documented at
https://thetelugucalendar.com/marriage-matching/method/ (accessed 2026-12-20).
Vashya and Yoni have lineage/table variants; this module explicitly identifies
the selected table set in every result. It does not infer relationship outcomes.
"""
from datetime import date
import math
import re


_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_TIME_RE = re.compile(r"^(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?$")

SIGNS = (
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
)
NAKSHATRAS = (
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni",
    "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha",
    "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha",
    "Shravana", "Dhanishta", "Shatabhisha", "Purva Bhadrapada",
    "Uttara Bhadrapada", "Revati",
)
MAX_POINTS = {
    "Varna": 1, "Vashya": 2, "Tara": 3, "Yoni": 4,
    "Graha Maitri": 5, "Gana": 6, "Bhakoot": 7, "Nadi": 8,
}

# Four-class Vashya convention in the selected Muhurta Chintamani table.
VASHYA_BY_SIGN = {
    "Aries": "Chatushpada", "Taurus": "Chatushpada",
    "Gemini": "Dvipada", "Cancer": "Jalachara",
    "Leo": "Chatushpada", "Virgo": "Dvipada",
    "Libra": "Dvipada", "Scorpio": "Keeta",
    "Sagittarius": "Chatushpada", "Capricorn": "Jalachara",
    "Aquarius": "Jalachara", "Pisces": "Jalachara",
}
VASHYA_ORDER = ("Dvipada", "Chatushpada", "Jalachara", "Keeta")
VASHYA_POINTS = (
    (2, 0.5, 0.5, 1),
    (0.5, 2, 2, 2),
    (0.5, 2, 2, 2),
    (1, 2, 2, 2),
)

YONI_BY_NAK = {
    "Ashwini": "Horse", "Shatabhisha": "Horse",
    "Bharani": "Elephant", "Revati": "Elephant",
    "Krittika": "Sheep", "Pushya": "Sheep",
    "Rohini": "Serpent", "Mrigashira": "Serpent",
    "Ardra": "Dog", "Mula": "Dog",
    "Punarvasu": "Cat", "Ashlesha": "Cat",
    "Magha": "Rat", "Purva Phalguni": "Rat",
    "Uttara Phalguni": "Cow", "Uttara Bhadrapada": "Cow",
    "Hasta": "Buffalo", "Swati": "Buffalo",
    "Chitra": "Tiger", "Vishakha": "Tiger",
    "Anuradha": "Deer", "Jyeshtha": "Deer",
    "Purva Ashadha": "Monkey", "Shravana": "Monkey",
    "Uttara Ashadha": "Mongoose",
    "Dhanishta": "Lion", "Purva Bhadrapada": "Lion",
}
YONI_ORDER = (
    "Horse", "Elephant", "Sheep", "Serpent", "Dog", "Cat", "Rat",
    "Cow", "Buffalo", "Tiger", "Deer", "Monkey", "Mongoose", "Lion",
)
# Bride rows, groom columns; corrected horse-buffalo and monkey-mongoose
# cells follow the cited verse/chart reconciliation.
YONI_POINTS = (
    (4,2,3,2,2,3,3,3,0,1,3,2,2,1),
    (2,4,3,2,2,3,3,3,3,2,2,2,2,0),
    (3,3,4,3,2,3,1,3,3,1,3,0,3,1),
    (2,2,3,4,2,2,1,1,2,2,2,2,0,2),
    (2,2,2,2,4,1,1,2,2,1,0,2,2,1),
    (2,2,3,2,1,4,0,2,2,1,2,2,2,2),
    (2,2,2,1,1,0,4,2,2,2,2,2,2,1),
    (3,2,3,1,2,2,2,4,3,0,3,2,3,1),
    (0,3,3,2,2,2,2,3,4,1,2,2,2,3),
    (1,2,1,2,1,1,2,0,1,4,2,1,2,2),
    (3,2,3,2,0,2,2,3,2,1,4,2,2,2),
    (2,3,0,2,2,2,2,2,2,1,2,4,2,3),
    (2,2,3,0,2,2,2,3,2,2,2,2,4,2),
    (1,0,1,2,1,2,1,1,3,2,2,2,2,4),
)

GANA_BY_NAK = {
    **dict.fromkeys(("Ashwini","Mrigashira","Punarvasu","Pushya","Hasta","Swati","Anuradha","Shravana","Revati"), "Deva"),
    **dict.fromkeys(("Bharani","Rohini","Ardra","Purva Phalguni","Uttara Phalguni","Purva Ashadha","Uttara Ashadha","Purva Bhadrapada","Uttara Bhadrapada"), "Manushya"),
    **dict.fromkeys(("Krittika","Ashlesha","Magha","Chitra","Vishakha","Jyeshtha","Mula","Dhanishta","Shatabhisha"), "Rakshasa"),
}
GANA_ORDER = ("Deva", "Manushya", "Rakshasa")
GANA_POINTS = ((6,5,1),(6,6,0),(0,0,6))

NADI_BY_NAK = {
    **dict.fromkeys(("Ashwini","Ardra","Punarvasu","Uttara Phalguni","Hasta","Jyeshtha","Mula","Shatabhisha","Purva Bhadrapada"), "Adi"),
    **dict.fromkeys(("Bharani","Mrigashira","Pushya","Purva Phalguni","Chitra","Anuradha","Purva Ashadha","Dhanishta","Uttara Bhadrapada"), "Madhya"),
    **dict.fromkeys(("Krittika","Rohini","Ashlesha","Magha","Swati","Vishakha","Uttara Ashadha","Shravana","Revati"), "Antya"),
}

VARNA_BY_SIGN = {
    **dict.fromkeys(("Cancer","Scorpio","Pisces"), 4),  # Brahmin
    **dict.fromkeys(("Aries","Leo","Sagittarius"), 3),  # Kshatriya
    **dict.fromkeys(("Taurus","Virgo","Capricorn"), 2),  # Vaishya
    **dict.fromkeys(("Gemini","Libra","Aquarius"), 1),  # Shudra
}
SIGN_LORD = {
    "Aries":"Mars", "Taurus":"Venus", "Gemini":"Mercury", "Cancer":"Moon",
    "Leo":"Sun", "Virgo":"Mercury", "Libra":"Venus", "Scorpio":"Mars",
    "Sagittarius":"Jupiter", "Capricorn":"Saturn", "Aquarius":"Saturn",
    "Pisces":"Jupiter",
}
GRAHA_ORDER = ("Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn")
GRAHA_MAITRI_POINTS = (
    (5,5,5,4,5,0,0),
    (5,5,4,1,4,0.5,0.5),
    (5,4,5,0.5,5,3,0.5),
    (4,1,0.5,5,0.5,5,4),
    (5,4,5,0.5,5,0.5,3),
    (0,0.5,3,5,0.5,5,5),
    (0,0.5,0.5,4,3,5,5),
)


def validate_birth_profile(profile, role="person"):
    """Validate profile data; coordinates must come from explicit place selection."""
    if not isinstance(profile, dict):
        raise ValueError(f"The {role} birth details must be provided as a mapping.")
    raw_date = profile.get("date")
    if not isinstance(raw_date, str) or not _DATE_RE.fullmatch(raw_date.strip()):
        raise ValueError(f"Enter the {role}'s birth date as YYYY-MM-DD.")
    date_value = raw_date.strip()
    try:
        date.fromisoformat(date_value)
    except ValueError as exc:
        raise ValueError(f"The {role}'s birth date is not a valid calendar date.") from exc
    raw_time = profile.get("time")
    if not isinstance(raw_time, str) or not _TIME_RE.fullmatch(raw_time.strip()):
        raise ValueError(f"Enter the {role}'s local birth time as HH:MM or HH:MM:SS.")
    time_value = raw_time.strip()
    if len(time_value) == 5:
        time_value += ":00"
    place = profile.get("place")
    if not isinstance(place, str) or not place.strip():
        raise ValueError(f"Enter the {role}'s birthplace.")
    place = " ".join(place.split())
    if len(place) > 300:
        raise ValueError(f"The {role}'s birthplace label is too long.")
    coordinates = []
    for field, low, high in (("latitude", -90.0, 90.0), ("longitude", -180.0, 180.0)):
        value = profile.get(field)
        if isinstance(value, bool):
            raise ValueError(f"The {role}'s {field} is invalid.")
        try:
            number = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Select a verified birthplace with valid {field} coordinates.") from exc
        if not math.isfinite(number) or not low <= number <= high:
            raise ValueError(f"The {role}'s {field} is outside the valid range.")
        coordinates.append(number)
    timezone_id = profile.get("timezone_id")
    if not isinstance(timezone_id, str) or not timezone_id.strip():
        raise ValueError(f"Resolve the IANA timezone for the {role}'s selected birthplace.")
    timezone_id = timezone_id.strip()
    if len(timezone_id) > 100 or any(ord(ch) < 33 for ch in timezone_id):
        raise ValueError(f"The {role}'s timezone identifier is invalid.")
    try:
        # Reuse the birthplace resolver so matching accepts only installed IANA
        # zones, not arbitrary non-empty labels that fail during UTC conversion.
        from core.places import resolve_timezone_id
        timezone_id = resolve_timezone_id(coordinates[0], coordinates[1], timezone_id)
    except ValueError as exc:
        raise ValueError(
            f"The {role}'s timezone must be a valid installed IANA timezone."
        ) from exc
    name = profile.get("name", "")
    if name is None:
        name = ""
    if not isinstance(name, str):
        raise ValueError(f"The {role}'s name must be text.")
    name = " ".join(name.split())[:100]
    return {
        "name": name, "date": date_value, "time": time_value, "place": place,
        "latitude": coordinates[0], "longitude": coordinates[1],
        "timezone_id": timezone_id,
    }


def validate_matching_inputs(bride, groom):
    """Validate bride and groom independently and return a stable pair."""
    return {
        "bride": validate_birth_profile(bride, "bride"),
        "groom": validate_birth_profile(groom, "groom"),
    }


def extract_chart_profile(chart, role="person"):
    """Extract validated sidereal Moon, Nakshatra, pada and ascendant facts."""
    if not isinstance(chart, dict):
        raise ValueError(f"The {role}'s calculated chart is missing or invalid.")
    systems = chart.get("systems")
    if systems is not None and not isinstance(systems, dict):
        raise ValueError(f"The {role}'s chart systems container is invalid.")
    systems = systems or {}
    if "Vedic (Sidereal)" in systems:
        vedic = systems["Vedic (Sidereal)"]
        if not isinstance(vedic, dict):
            raise ValueError(f"The {role}'s chart has no valid Vedic sidereal section.")
    else:
        vedic = chart.get("Vedic (Sidereal)")
        if not isinstance(vedic, dict):
            raise ValueError(f"The {role}'s chart has no valid Vedic sidereal section.")
    required = ("ascendant", "moon_sign", "nakshatra", "pada")
    if any(not vedic.get(key) for key in required):
        raise ValueError(f"The {role}'s chart is missing required Moon or ascendant details.")
    pada = vedic.get("pada")
    if isinstance(pada, bool) or not isinstance(pada, int) or not 1 <= pada <= 4:
        raise ValueError(f"The {role}'s Nakshatra pada is invalid.")
    positions = vedic.get("positions")
    if not isinstance(positions, dict) or "Moon" not in positions:
        raise ValueError(f"The {role}'s chart is missing the sidereal Moon longitude.")
    value = positions["Moon"]
    if isinstance(value, bool):
        raise ValueError(f"The {role}'s sidereal Moon longitude is invalid.")
    try:
        moon_longitude = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"The {role}'s sidereal Moon longitude is invalid.") from exc
    if not math.isfinite(moon_longitude) or not 0 <= moon_longitude < 360:
        raise ValueError(f"The {role}'s sidereal Moon longitude is outside 0–360 degrees.")
    sign_index = int(moon_longitude // 30)
    nak_index = int(moon_longitude / (360.0 / 27.0))
    if NAKSHATRAS[nak_index] != vedic["nakshatra"]:
        raise ValueError(f"The {role}'s Nakshatra label does not match its Moon longitude.")
    expected_pada = int(moon_longitude / (360.0 / 108.0)) % 4 + 1
    if pada != expected_pada:
        raise ValueError(f"The {role}'s Nakshatra pada does not match its Moon longitude.")
    if vedic["ascendant"] not in SIGNS:
        raise ValueError(f"The {role}'s ascendant sign is invalid.")
    if SIGNS[sign_index] != vedic["moon_sign"]:
        raise ValueError(f"The {role}'s Moon-sign label does not match its Moon longitude.")
    return {
        "ascendant": str(vedic["ascendant"]), "moon_sign": SIGNS[sign_index],
        "nakshatra": NAKSHATRAS[nak_index], "nakshatra_index": nak_index,
        "pada": pada, "moon_longitude": moon_longitude,
        "method": "Vedic sidereal chart fields from core.astro_engine.calculate_chart",
    }


def _koota(name, bride_value, groom_value, points, maximum, explanation):
    return {
        "name": name, "bride": bride_value, "groom": groom_value,
        "points": points, "maximum": maximum, "explanation": explanation,
    }


def calculate_ashtakoota(bride_chart, groom_chart):
    """Calculate all eight kootas from two validated Vedic sidereal chart outputs.

    Bride is the row/first reference and groom is the column/second reference
    for directional tables, matching the selected classical source convention.
    """
    bride = extract_chart_profile(bride_chart, "bride")
    groom = extract_chart_profile(groom_chart, "groom")
    bs, gs = bride["moon_sign"], groom["moon_sign"]
    bn, gn = bride["nakshatra"], groom["nakshatra"]
    bi, gi = bride["nakshatra_index"], groom["nakshatra_index"]

    bride_varna, groom_varna = VARNA_BY_SIGN[bs], VARNA_BY_SIGN[gs]
    varna = 1 if groom_varna >= bride_varna else 0

    bride_vashya, groom_vashya = VASHYA_BY_SIGN[bs], VASHYA_BY_SIGN[gs]
    vashya = VASHYA_POINTS[VASHYA_ORDER.index(bride_vashya)][VASHYA_ORDER.index(groom_vashya)]

    tara_forward = ((gi - bi) % 27) + 1
    tara_reverse = ((bi - gi) % 27) + 1
    tara_favourable = lambda count: (count - 1) % 9 + 1 not in (1, 3, 5, 7)
    tara = 1.5 * (int(tara_favourable(tara_forward)) + int(tara_favourable(tara_reverse)))

    bride_yoni, groom_yoni = YONI_BY_NAK[bn], YONI_BY_NAK[gn]
    yoni = YONI_POINTS[YONI_ORDER.index(bride_yoni)][YONI_ORDER.index(groom_yoni)]

    bride_lord, groom_lord = SIGN_LORD[bs], SIGN_LORD[gs]
    maitri = GRAHA_MAITRI_POINTS[GRAHA_ORDER.index(bride_lord)][GRAHA_ORDER.index(groom_lord)]

    bride_gana, groom_gana = GANA_BY_NAK[bn], GANA_BY_NAK[gn]
    gana = GANA_POINTS[GANA_ORDER.index(bride_gana)][GANA_ORDER.index(groom_gana)]

    sign_distance = (SIGNS.index(gs) - SIGNS.index(bs)) % 12 + 1
    reverse_distance = (SIGNS.index(bs) - SIGNS.index(gs)) % 12 + 1
    bhakoot = 0 if (sign_distance, reverse_distance) in (
        (2,12),(12,2),(5,9),(9,5),(6,8),(8,6)
    ) else 7

    bride_nadi, groom_nadi = NADI_BY_NAK[bn], NADI_BY_NAK[gn]
    nadi = 0 if bride_nadi == groom_nadi else 8

    kootas = [
        _koota("Varna", bride_varna, groom_varna, varna, 1,
               "Traditional Moon-sign varna hierarchy; full point when groom varna is equal or higher."),
        _koota("Vashya", bride_vashya, groom_vashya, vashya, 2,
               "Four-class Muhurta Chintamani sign table; sign-only Sagittarius/Capricorn convention."),
        _koota("Tara", {"forward_count":tara_forward,"favourable":tara_favourable(tara_forward)},
               {"reverse_count":tara_reverse,"favourable":tara_favourable(tara_reverse)}, tara, 3,
               "Mutual birth-star count; Janma, Vipat, Pratyari and Vadha (1, 3, 5 and 7) are unfavourable."),
        _koota("Yoni", bride_yoni, groom_yoni, yoni, 4,
               "Fourteen-animal Muhurta Chintamani matrix; table variants exist."),
        _koota("Graha Maitri", bride_lord, groom_lord, maitri, 5,
               "Natural friendship table of the two Moon-sign lords."),
        _koota("Gana", bride_gana, groom_gana, gana, 6,
               "Directional bride-row/groom-column Deva, Manushya and Rakshasa matrix."),
        _koota("Bhakoot", {"moon_sign":bs,"distance_to_groom":sign_distance},
               {"moon_sign":gs,"distance_to_bride":reverse_distance}, bhakoot, 7,
               "2/12, 5/9 and 6/8 sign relationships score zero in this table."),
        _koota("Nadi", bride_nadi, groom_nadi, nadi, 8,
               "Adi, Madhya and Antya birth-star groups; same Nadi scores zero."),
    ]
    total = round(sum(item["points"] for item in kootas), 2)
    exceptions = []
    if bhakoot == 0 and bride_lord == groom_lord:
        exceptions.append("Same Moon-sign lord is a traditional Bhakoot-parihara condition; verify lineage rules and Nadi before interpretation.")
    if bhakoot == 0 and bride_lord != groom_lord:
        exceptions.append("Check whether the two Moon-sign lords are mutual friends for the cited Bhakoot-parihara rule.")
    if gana == 0:
        exceptions.append("Traditional Gana-parihara may consider Rashi and Navamsa lords; not evaluated in this Ashtakoota-only stage.")
    if nadi == 0:
        exceptions.append("Same-Nadi exception conditions require additional Rashi/Nakshatra context; not applied automatically.")
    return {
        "system": "Ashtakoota / Guna Milan",
        "table_convention": "Muhurta Chintamani-based table set; four-class Vashya and corrected Yoni matrix",
        "bride": bride, "groom": groom, "kootas": kootas,
        "total_points": total, "maximum_points": 36,
        "traditional_minimum_reference": 18,
        "exceptions_to_review": exceptions,
        "limitations": [
            "Traditional cultural matching framework, not a scientifically validated predictor of relationship success.",
            "Vashya and Yoni tables vary by textual lineage; this result records the selected convention.",
            "Sign-only Vashya mapping does not split Sagittarius and Capricorn at 15 degrees.",
            "Bhakoot and Nadi parihara are listed for review but do not alter the raw score.",
            "Manglik/Kuja, Rajju, Vedha, Mahendra and Stree Deergha are assessed separately; descriptive D1/D9 seventh-house comparison is reported separately, while advanced eighth-house and aspect-based synthesis remain outside this stage.",
            "The result must not be used alone to decide whether to marry.",
        ],
    }
