"""Comparative numerology and palm-observation helpers.

These are educational implementations, not validated prediction methods.
Palmistry deliberately records user-observed features; it does not infer
lines from birth data or pretend that image recognition has occurred.
"""
from collections import Counter
import re
from datetime import date

PYTHAGOREAN = {c: (i - 1) % 9 + 1 for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ", 1)}
CHALDEAN_GROUPS = {
    1: "AIJQY", 2: "BKR", 3: "CGLS", 4: "DMT", 5: "EHNX",
    6: "UVW", 7: "OZ", 8: "FP",
}
CHALDEAN = {c: n for n, chars in CHALDEAN_GROUPS.items() for c in chars}
GREEK_VALUES = {"A":1,"B":2,"G":3,"D":4,"E":5,"Z":7,"H":8,"Q":9,
                "I":10,"K":20,"L":30,"M":40,"N":50,"X":60,"O":70,
                "P":80,"R":100,"S":200,"T":300,"Y":400,"F":500,
                "C":600,"W":800}
HEBREW_VALUES = {"A":1,"B":2,"G":3,"D":4,"H":5,"W":6,"Z":7,"X":8,
                 "T":9,"I":10,"K":20,"L":30,"M":40,"N":50,"S":60,
                 "O":70,"P":80,"C":90,"Q":100,"R":200,"F":300,"V":400}

def _letters(value):
    return re.sub(r"[^A-Z]", "", str(value or "").upper())

def _reduce(n, keep_masters=True):
    n = abs(int(n))
    while n > 9 and not (keep_masters and n in (11, 22, 33)):
        n = sum(int(x) for x in str(n))
    return n

def _sum_name(name, table):
    return sum(table.get(ch, 0) for ch in _letters(name))

def _lo_shu_digits(birth_date):
    return [int(ch) for ch in birth_date.strftime("%Y%m%d") if ch != "0"]

def calculate_numerology(name, birth_date, reference_date=None):
    """Return six distinct tradition-labelled calculations and their inputs."""
    if isinstance(birth_date, str):
        birth_date = date.fromisoformat(birth_date)
    letters = _letters(name)
    digits = _lo_shu_digits(birth_date)
    life_total = sum(int(x) for x in birth_date.strftime("%Y%m%d"))
    birth_total = birth_date.day
    pyth_name = _sum_name(letters, PYTHAGOREAN) if letters else None
    chal_name = _sum_name(letters, CHALDEAN) if letters else None
    # A documented, deterministic Latin-letter transliteration proxy.
    # It is not Hebrew/Greek-language gematria for Bengali, Hindi or Sanskrit.
    greek_total = _sum_name(letters, GREEK_VALUES) if letters else None
    hebrew_total = _sum_name(letters, HEBREW_VALUES) if letters else None
    counts = Counter(digits)
    grid = {str(n): counts[n] for n in range(1, 10)}
    # Extended Pythagorean name numbers: vowels (soul urge), consonants
    # (personality), birthday, attitude, and maturity.
    vowels = sum(PYTHAGOREAN.get(ch, 0) for ch in letters if ch in "AEIOU")
    consonants = sum(PYTHAGOREAN.get(ch, 0) for ch in letters if ch not in "AEIOU")
    month_root = _reduce(birth_date.month, False)
    day_root = _reduce(birth_date.day, False)
    year_root = _reduce(sum(int(ch) for ch in str(birth_date.year)))
    pinnacle_1 = _reduce(month_root + day_root)
    pinnacle_2 = _reduce(day_root + year_root)
    pinnacle_3 = _reduce(pinnacle_1 + pinnacle_2)
    pinnacle_4 = _reduce(month_root + year_root)
    challenge_1 = abs(month_root - day_root)
    challenge_2 = abs(day_root - year_root)
    challenge_3 = abs(challenge_1 - challenge_2)
    challenge_4 = abs(month_root - year_root)
    reference_date = reference_date or date.today()
    personal_year = _reduce(month_root + day_root + _reduce(sum(int(ch) for ch in str(reference_date.year))))
    personal_month = _reduce(personal_year + reference_date.month)
    personal_day = _reduce(personal_month + reference_date.day)
    weekday_lords = ("Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Sun")
    weekday = birth_date.strftime("%A")
    return {
        "Pythagorean": {
            "life_path": _reduce(life_total), "expression": _reduce(pyth_name) if pyth_name is not None else None,
            "method": "Full birth-date digit sum and A=1…Z=8/9 cycle."
        },
        "Chaldean": {
            "name_number": _reduce(chal_name, False) if chal_name is not None else None,
            "compound_name_total": chal_name,
            "method": "Traditional 1–8 letter grouping; 9 is not assigned to letters."
        },
        "Pythagorean Extended": {
            "soul_urge": _reduce(vowels) if letters else None,
            "personality": _reduce(consonants) if letters else None,
            "birthday_number": _reduce(birth_date.day, False),
            "attitude_number": _reduce(birth_date.month + birth_date.day),
            "maturity_number": _reduce(_reduce(life_total) + (_reduce(pyth_name) if pyth_name is not None else 0)),
            "pinnacles": [pinnacle_1, pinnacle_2, pinnacle_3, pinnacle_4],
            "challenges": [challenge_1, challenge_2, challenge_3, challenge_4],
            "personal_year": personal_year,
            "personal_month": personal_month,
            "personal_day": personal_day,
            "reference_date": reference_date.isoformat(),
            "method": "Extended Pythagorean cycles; Y is treated as a consonant, and cycle interpretations remain traditional."
        },
        "Birth Weekday Numerology": {
            "weekday": weekday,
            "weekday_lord": weekday_lords[birth_date.weekday()],
            "method": "Seven-day planetary weekday correspondence; cultural tradition, not a validated personality measure."
        },
        "Indian Ank Jyotish (birth-number layer)": {
            "moolank": _reduce(birth_total, False),
            "bhagyank": _reduce(life_total),
            "method": "Birth-day root and full-date destiny-number layer; simplified."
        },
        "Chinese Lo Shu Grid": {
            "grid": grid, "missing_numbers": [n for n in range(1,10) if counts[n] == 0],
            "method": "Birth-date digit frequency in the 3×3 Lo Shu arrangement; zeros omitted."
        },
        "Hebrew Gematria (Latin proxy)": {
            "name_total": hebrew_total,
            "method": "Latin transliteration proxy only; not authentic Hebrew spelling or gematria."
        },
        "Greek Isopsephy (Latin proxy)": {
            "name_total": greek_total,
            "method": "Latin-letter proxy only; not authentic Greek spelling or isopsephy."
        },
    }

PALM_FEATURES = {
    "hand_shape": ("Earth","Air","Fire","Water","not_observed"),
    "life_line": ("deep","light","curved","straight","unclear","not_observed"),
    "head_line": ("straight","sloping","long","short","joined_at_start","unclear","not_observed"),
    "heart_line": ("curved","straight","high","low","unclear","not_observed"),
    "fate_line": ("clear","faint","fragmented","absent","unclear","not_observed"),
    "thumb": ("flexible","firm","wide_angle","narrow_angle","unclear","not_observed"),
    "fingers": ("long","short","balanced","unclear","not_observed"),
    "life_line_quality": ("clear","moderate","faint","fragmented","unclear","not_observed"),
    "head_line_quality": ("clear","moderate","faint","fragmented","unclear","not_observed"),
    "heart_line_quality": ("clear","moderate","faint","fragmented","unclear","not_observed"),
    "fate_line_quality": ("clear","moderate","faint","fragmented","unclear","not_observed"),
    "mount_jupiter": ("low","balanced","prominent","very_prominent","not_assessed"),
    "mount_saturn": ("low","balanced","prominent","very_prominent","not_assessed"),
    "mount_apollo": ("low","balanced","prominent","very_prominent","not_assessed"),
    "mount_mercury": ("low","balanced","prominent","very_prominent","not_assessed"),
    "mount_venus": ("low","balanced","prominent","very_prominent","not_assessed"),
    "mount_luna": ("low","balanced","prominent","very_prominent","not_assessed"),
    "mount_upper_mars": ("low","balanced","prominent","very_prominent","not_assessed"),
    "mount_lower_mars": ("low","balanced","prominent","very_prominent","not_assessed"),
    "fingerprint_thumb": ("arch","tented_arch","ulnar_loop","radial_loop","plain_whorl","central_pocket_whorl","double_loop_whorl","accidental_whorl","not_assessed"),
    "fingerprint_index": ("arch","tented_arch","ulnar_loop","radial_loop","plain_whorl","central_pocket_whorl","double_loop_whorl","accidental_whorl","not_assessed"),
    "fingerprint_middle": ("arch","tented_arch","ulnar_loop","radial_loop","plain_whorl","central_pocket_whorl","double_loop_whorl","accidental_whorl","not_assessed"),
    "fingerprint_ring": ("arch","tented_arch","ulnar_loop","radial_loop","plain_whorl","central_pocket_whorl","double_loop_whorl","accidental_whorl","not_assessed"),
    "fingerprint_little": ("arch","tented_arch","ulnar_loop","radial_loop","plain_whorl","central_pocket_whorl","double_loop_whorl","accidental_whorl","not_assessed"),
    "mounts": ("Jupiter","Saturn","Apollo","Mercury","Venus","Luna","Mars","not_assessed"),
}

def validate_palm_observations(observations):
    """Validate one hand's manually supplied observations; no diagnosis."""
    if not isinstance(observations, dict):
        raise ValueError("Palm observations must be an object.")
    clean = {}
    for key, allowed in PALM_FEATURES.items():
        value = observations.get(key, [] if key == "mounts" else "not_observed")
        if key == "mounts":
            if not isinstance(value, (list, tuple)):
                raise ValueError("Mounts must be a list.")
            invalid = [v for v in value if v not in allowed]
            if invalid:
                raise ValueError("Unknown palm mount.")
            clean[key] = list(dict.fromkeys(value))
        else:
            if value not in allowed:
                raise ValueError("Invalid value for palm feature: " + key)
            clean[key] = value
    return clean

def compare_palms(left, right):
    """Return bilateral observations for six clearly labelled palmistry lenses."""
    left = validate_palm_observations(left or {})
    right = validate_palm_observations(right or {})
    return {
        "Hasta Samudrika (Indian tradition)": {"left": left, "right": right},
        "Chinese Shou Xiang": {"left": left, "right": right},
        "Western Cheiromancy": {"left": left, "right": right},
        "Cheiro-style hand reading": {"left": left, "right": right},
        "Benham-style hand analysis": {"left": left, "right": right},
        "Modern descriptive hand morphology": {
            "left": {k:left[k] for k in ("hand_shape","thumb","fingers")},
            "right": {k:right[k] for k in ("hand_shape","thumb","fingers")},
            "note": "Descriptive morphology only; not destiny prediction or medical assessment."
        },
    }

def palm_input_status(left, right):
    left_ok = bool(left and any(v not in ("not_observed", "unclear", None, [], "") for v in left.values()))
    right_ok = bool(right and any(v not in ("not_observed", "unclear", None, [], "") for v in right.values()))
    return {"left_provided": left_ok, "right_provided": right_ok,
            "ready": left_ok and right_ok,
            "message": "Both hands have observations." if left_ok and right_ok
                       else "Palmistry comparison is pending observations for both hands."}


# Native-script engines supersede the historical Latin proxy rows when the
# corresponding alphabet is actually present in the user's name.
_legacy_calculate_numerology = calculate_numerology

def calculate_numerology(name, birth_date, reference_date=None):
    from core.native_numerology import (
        hebrew_gematria, greek_isopsephy, bengali_katapayadi,
        sanskrit_katapayadi,
    )
    result = _legacy_calculate_numerology(name, birth_date, reference_date)
    text = str(name or "")
    hebrew = any("\\u0590" <= ch <= "\\u05ff" for ch in text)
    greek = any("\\u0370" <= ch <= "\\u03ff" for ch in text)
    bengali = any("\\u0980" <= ch <= "\\u09ff" for ch in text)
    devanagari = any("\\u0900" <= ch <= "\\u097f" for ch in text)
    if hebrew:
        result["Hebrew Gematria"] = hebrew_gematria(text)
        result.pop("Hebrew Gematria (Latin proxy)", None)
    else:
        result["Hebrew Gematria (Latin proxy)"]["method"] = (
            "Unavailable for non-Hebrew input; enter the name in Hebrew script "
            "for Mispar Hechrechi. Latin proxy is not authentic Hebrew gematria."
        )
    if greek:
        result["Greek Isopsephy"] = greek_isopsephy(text)
        result.pop("Greek Isopsephy (Latin proxy)", None)
    else:
        result["Greek Isopsephy (Latin proxy)"]["method"] = (
            "Unavailable for non-Greek input; enter the name in Greek script "
            "for Milesian/Ionic isopsephy. Latin proxy is not authentic Greek."
        )
    if bengali:
        result["Bengali-script Katapayadi"] = bengali_katapayadi(text)
    if devanagari:
        result["Sanskrit/Devanagari Katapayadi"] = sanskrit_katapayadi(text)
    return result
