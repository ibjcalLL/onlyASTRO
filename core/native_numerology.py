"""Native-script numerology engines for Hebrew, Greek and Indic scripts.

Hebrew Gematria and Greek Isopsephy are calculated from native letters, never
from a Latin transliteration. Indic input uses the historically documented
Katapayadi consonant-number encoding (not a claim that Bengali has one
universal modern numerology alphabet). Vowels/diacritics are ignored there.
Interpretations and remedies are reflective cultural prompts, not evidence-
based predictions or medical/financial advice.
"""
from __future__ import annotations

import unicodedata
from collections import Counter

HEBREW_VALUES = {
    "א":1, "ב":2, "ג":3, "ד":4, "ה":5, "ו":6, "ז":7, "ח":8, "ט":9,
    "י":10, "כ":20, "ך":20, "ל":30, "מ":40, "ם":40, "נ":50, "ן":50,
    "ס":60, "ע":70, "פ":80, "ף":80, "צ":90, "ץ":90, "ק":100,
    "ר":200, "ש":300, "ת":400,
}
HEBREW_FINAL_GADOL = {"ך":500, "ם":600, "ן":700, "ף":800, "ץ":900}
GREEK_VALUES = {
    "α":1, "β":2, "γ":3, "δ":4, "ε":5, "ϛ":6, "ς":200, "ζ":7, "η":8,
    "θ":9, "ι":10, "κ":20, "λ":30, "μ":40, "ν":50, "ξ":60, "ο":70,
    "π":80, "ϟ":90, "ρ":100, "σ":200, "τ":300, "υ":400, "φ":500,
    "χ":600, "ψ":700, "ω":800, "ϡ":900,
}
# Katapayadi: consonants in each varga receive 1..5; next groups 6..9.
# Mapping is by phonetic consonant, represented in Bengali and Devanagari.
# Classical Katapayadi consonant values: ka/ṭa/pa/ya=1,
# kha/ṭha/pha/ra=2, ga/ḍa/ba/la=3, gha/ḍha/bha/va=4,
# ṅa/ṇa/ma/śa=5, ca/ta/ṣa=6, cha/tha/sa=7,
# ja/da/ha=8, jha/dha=9, ña/na=0.
_KATA_VALUES = {
    # Devanagari
    **dict.fromkeys("कटपय", 1), **dict.fromkeys("खठफर", 2),
    **dict.fromkeys("गडबल", 3), **dict.fromkeys("घढभव", 4),
    **dict.fromkeys("ङणमश", 5), **dict.fromkeys("चतष", 6),
    **dict.fromkeys("छथस", 7), **dict.fromkeys("जदह", 8),
    **dict.fromkeys("झध", 9), **dict.fromkeys("ञन", 0),
    # Bengali phonetic equivalents; ব is b, ভ is bh.
    **dict.fromkeys("কটপয", 1), **dict.fromkeys("খঠফর", 2),
    **dict.fromkeys("গডবল", 3), **dict.fromkeys("ঘঢভ", 4),
    **dict.fromkeys("ঙণমশ", 5), **dict.fromkeys("চতষ", 6),
    **dict.fromkeys("ছথস", 7), **dict.fromkeys("জদহ", 8),
    **dict.fromkeys("ঝধ", 9), **dict.fromkeys("ঞন", 0),
}

def _normal(value):
    """Normalize a bounded user-supplied name without coercing other types."""
    if not isinstance(value, str):
        raise TypeError("Numerology input must be text.")
    value = value.strip()
    if len(value) > 256:
        raise ValueError("Numerology input must not exceed 256 characters.")
    return unicodedata.normalize("NFC", value)

def _reduce_digits(total, keep_masters=False):
    n = abs(int(total))
    while n > 9 and not (keep_masters and n in (11, 22, 33)):
        n = sum(int(c) for c in str(n))
    return n

def hebrew_gematria(text, final_letter_mode="standard"):
    """Return standard or Mispar Gadol values, retaining per-letter audit."""
    if final_letter_mode not in ("standard", "gadol"):
        raise ValueError("final_letter_mode must be 'standard' or 'gadol'.")
    source = _normal(text)
    rows = []
    for ch in source:
        if ch in HEBREW_VALUES:
            value = HEBREW_FINAL_GADOL.get(ch, HEBREW_VALUES[ch]) if final_letter_mode == "gadol" else HEBREW_VALUES[ch]
            rows.append({"letter": ch, "value": value})
    if not rows:
        raise ValueError("Enter at least one Hebrew letter (א–ת).")
    total = sum(row["value"] for row in rows)
    return {"system":"Hebrew Gematria", "mode":"Mispar Gadol" if final_letter_mode == "gadol" else "standard",
            "letters":rows, "total":total, "reduced":_reduce_digits(total),
            "method":"Native Hebrew letter values; niqqud and punctuation are ignored."}

def greek_isopsephy(text):
    """Return classical Greek alphabetic numeral values (including archaic signs)."""
    source = unicodedata.normalize("NFD", _normal(text)).lower()
    source = "".join(ch for ch in source if unicodedata.category(ch) != "Mn")
    rows = [{"letter":ch, "value":GREEK_VALUES[ch]} for ch in source if ch in GREEK_VALUES]
    if not rows:
        raise ValueError("Enter at least one Greek letter (Α–Ω).")
    total = sum(row["value"] for row in rows)
    return {"system":"Greek Isopsephy", "letters":rows, "total":total,
            "reduced":_reduce_digits(total),
            "method":"Native Greek alphabetic numerals; stigma (ϛ)=6, koppa (ϟ)=90 and sampi (ϡ)=900 are supported; tonos and punctuation are ignored."}

def katapayadi_value(text, script):
    """Encode Bengali or Devanagari consonants with Katapayadi, rightmost first."""
    if script not in ("bengali", "devanagari"):
        raise ValueError("script must be 'bengali' or 'devanagari'.")
    source = _normal(text)
    allowed_range = (0x0980, 0x09FF) if script == "bengali" else (0x0900, 0x097F)
    other_range = (0x0900, 0x097F) if script == "bengali" else (0x0980, 0x09FF)
    if any(other_range[0] <= ord(ch) <= other_range[1] for ch in source):
        raise ValueError("Input contains consonants from a different Indic script.")
    script_source = "".join(
        ch for ch in source if allowed_range[0] <= ord(ch) <= allowed_range[1]
    )
    rows = [{"letter":ch, "digit":_KATA_VALUES[ch]} for ch in script_source
            if ch in _KATA_VALUES]
    if not rows:
        raise ValueError("Enter at least one supported Bengali/Devanagari consonant.")
    digits = [row["digit"] for row in rows]
    encoded_digits = list(reversed(digits))\n    # Preserve a zero-valued final consonant as the trailing place in the\n    # conventional right-to-left reading rather than losing it as a leading 0.\n    if len(encoded_digits) > 1 and encoded_digits[0] == 0:\n        encoded_digits = encoded_digits[1:] + [0]\n    encoded = int("".join(str(d) for d in encoded_digits))
    return {"system":"Katapayadi", "script":script, "consonants":rows,
            "digits_in_reading_order":digits, "encoded_number":encoded,
            "method":"Traditional Katapayadi consonant encoding; vowels, vowel signs and punctuation carry no digit. Digits are read right-to-left (अङ्कानां वामतो गतिः)."}

SYSTEM_REMEDY_GUIDANCE = {
    "Hebrew Gematria": {
        "11":"Use the traditional interpretive association only as a study prompt; compare the actual Hebrew word and its textual context.",
        "22":"Study the spelling, root and source passage before assigning symbolic meaning.",
        "default":"Keep the original Hebrew spelling and source text alongside the total; do not turn a number into a deterministic prediction."
    },
    "Greek Isopsephy": {
        "11":"Compare the Greek spelling, grammatical form and historical text before interpreting the total.",
        "22":"Record the exact Greek word and its literary context; avoid assuming a universal number meaning.",
        "default":"Use the total as a historical/textual comparison aid, not as a personal fate score."
    },
    "Katapayadi (Bengali)": {
        "default":"Preserve the original Bengali spelling and document the consonant sequence; use the encoded value as a traditional mnemonic, not a forecast."
    },
    "Katapayadi (Devanagari)": {
        "default":"Preserve the original Devanagari spelling and document the consonant sequence; use the encoded value as a traditional mnemonic, not a forecast."
    },
}

def numerology_specific_remedies(calculations):
    """Return system-scoped non-prescriptive practices; never cross-map to grahas."""
    if not isinstance(calculations, dict):
        raise ValueError("calculations must be a mapping.")
    out = []
    for label, result in calculations.items():
        if not isinstance(result, dict):
            continue
        system = result.get("system", label)
        if system == "Katapayadi":
            system = "Katapayadi (Bengali)" if result.get("script") == "bengali" else "Katapayadi (Devanagari)"
        total = result.get("total", result.get("encoded_number"))
        if isinstance(total, bool) or not isinstance(total, int):
            continue
        if system not in SYSTEM_REMEDY_GUIDANCE:
            continue
        rules = SYSTEM_REMEDY_GUIDANCE[system]
        prompt = rules.get(str(total), rules["default"])
        out.append({"system":system, "number":total, "basis":"native-script calculation",
                    "practice":prompt,
                    "caution":"No gemstone, fast, paid ritual, health treatment, financial decision or guaranteed outcome is prescribed."})
    return out

def calculate_native_script_numerology(name):
    """Calculate every native-script method applicable to the supplied name."""
    source = _normal(name)
    results = {}
    if any(ch in HEBREW_VALUES for ch in source):
        results["Hebrew Gematria"] = hebrew_gematria(source)
    if any(ch.lower() in GREEK_VALUES for ch in source):
        results["Greek Isopsephy"] = greek_isopsephy(source)
    bengali_source = "".join(ch for ch in source if "\u0980" <= ch <= "\u09ff")
    if any(ch in _KATA_VALUES for ch in bengali_source):
        results["Native Bengali numerology"] = katapayadi_value(bengali_source, "bengali")
        results["Native Bengali numerology"]["system"] = "Katapayadi (Bengali)"
    devanagari_source = "".join(ch for ch in source if "\u0900" <= ch <= "\u097f")
    if any(ch in _KATA_VALUES for ch in devanagari_source):
        results["Native Devanagari/Sanskrit numerology"] = katapayadi_value(devanagari_source, "devanagari")
        results["Native Devanagari/Sanskrit numerology"]["system"] = "Katapayadi (Devanagari)"
    return results

def audit_numerology_reference_tables():
    """Check fixed reference-table invariants without claiming textual authority.

    The audit verifies implementation consistency for the documented standard
    Hebrew, Greek and Katapayadi tables. It cannot establish that a tradition's
    historical interpretation is universal or resolve lineage variants.
    """
    issues = []
    expected_hebrew_final = {"ך": 500, "ם": 600, "ן": 700, "ף": 800, "ץ": 900}
    if HEBREW_FINAL_GADOL != expected_hebrew_final:
        issues.append("Hebrew Mispar Gadol final-letter values differ from the declared reference table.")
    for letter, value in HEBREW_FINAL_GADOL.items():
        if letter not in HEBREW_VALUES or not isinstance(value, int) or value <= HEBREW_VALUES[letter]:
            issues.append("Hebrew final-letter value is missing or inconsistent: " + letter)

    expected_greek = {"α": 1, "ι": 10, "ρ": 100, "σ": 200, "ω": 800,
                      "ϛ": 6, "ϟ": 90, "ϡ": 900, "ς": 200}
    for letter, expected in expected_greek.items():
        if GREEK_VALUES.get(letter) != expected:
            issues.append("Greek alphabetic numeral value is inconsistent: " + letter)

    expected_katapayadi = {
        "क": 1, "ख": 2, "ग": 3, "घ": 4, "ङ": 5,
        "च": 6, "छ": 7, "ज": 8, "झ": 9, "ञ": 0,
        "ক": 1, "খ": 2, "গ": 3, "ঘ": 4, "ঙ": 5,
        "চ": 6, "ছ": 7, "জ": 8, "ঝ": 9, "ঞ": 0,
    }
    for letter, expected in expected_katapayadi.items():
        if _KATA_VALUES.get(letter) != expected:
            issues.append("Katapayadi consonant value is inconsistent: " + letter)

    for system, guidance in SYSTEM_REMEDY_GUIDANCE.items():
        if not isinstance(guidance, dict) or "default" not in guidance:
            issues.append("Numerology guidance lacks a default prompt: " + system)
        for prompt in guidance.values() if isinstance(guidance, dict) else ():
            if not isinstance(prompt, str) or not prompt.strip():
                issues.append("Numerology guidance contains an empty/non-text prompt: " + system)

    return {
        "systems_checked": ["Hebrew Gematria", "Greek Isopsephy",
                            "Katapayadi (Bengali)", "Katapayadi (Devanagari)"],
        "hebrew_entries": len(HEBREW_VALUES),
        "greek_entries": len(GREEK_VALUES),
        "katapayadi_entries": len(_KATA_VALUES),
        "issue_count": len(issues),
        "issues": issues,
        "table_invariants_pass": not issues,
        "historical_source_review_required": True,
    }
