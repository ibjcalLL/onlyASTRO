"""Native-script numerology engines with explicit historical provenance.

Hebrew: standard absolute-value gematria (Mispar Hechrechi).
Greek: Milesian/Ionic alphabetic numerals (Isopsephy).
Bengali and Sanskrit/Devanagari: Katapayadi consonant encoding. This is a
historical Indian encoding convention, not a universal Bengali name-number
tradition. Vowels/diacritics carry no value; conjuncts are read by consonant.
"""
from __future__ import annotations
import unicodedata

HEBREW = {
    "א":1,"ב":2,"ג":3,"ד":4,"ה":5,"ו":6,"ז":7,"ח":8,"ט":9,
    "י":10,"כ":20,"ך":20,"ל":30,"מ":40,"ם":40,"נ":50,"ן":50,
    "ס":60,"ע":70,"פ":80,"ף":80,"צ":90,"ץ":90,"ק":100,
    "ר":200,"ש":300,"ת":400,
}
GREEK = {
    "α":1,"β":2,"γ":3,"δ":4,"ε":5,"ϛ":6,"ϝ":6,"Ϛ":6,"Ϝ":6,
    "ζ":7,"η":8,"θ":9,"ι":10,"κ":20,"λ":30,"μ":40,"ν":50,
    "ξ":60,"ο":70,"π":80,"ϟ":90,"Ϟ":90,"ρ":100,"σ":200,
    "ς":200,"τ":300,"υ":400,"φ":500,"χ":600,"ψ":700,"ω":800,
    "ϡ":900,"Ϡ":900,
}
# Katapayadi: consonants map to digits; vowels are zero/ignored. The table
# includes standard Sanskrit consonant values and common Bengali equivalents.
KATAPAYADI_DEVANAGARI = {
    **dict(zip("कखगघङ", (1,2,3,4,5))),
    **dict(zip("चछजझञ", (6,7,8,9,0))),
    **dict(zip("टठडढण", (1,2,3,4,5))),
    **dict(zip("तथदधन", (6,7,8,9,0))),
    **dict(zip("पफबभम", (1,2,3,4,5))),
    **dict(zip("यरलव", (1,2,3,4))),
    **dict(zip("शषसह", (5,6,7,8))),
    "ळ":3,
}
KATAPAYADI_BENGALI = {
    **dict(zip("কখগঘঙ", (1,2,3,4,5))),
    **dict(zip("চছজঝঞ", (6,7,8,9,0))),
    **dict(zip("টঠডঢণ", (1,2,3,4,5))),
    **dict(zip("তথদধন", (6,7,8,9,0))),
    **dict(zip("পফবভম", (1,2,3,4,5))),
    **dict(zip("যরল", (1,2,3))),\n    "ব":3,"ৱ":4,
    **dict(zip("শষসহ", (5,6,7,8))),
    "ড়":1,"ঢ়":2,"য়":1,
}

def _normal(s):
    return unicodedata.normalize("NFC", str(s or "")).strip()

def _reduce(n):
    n = abs(int(n))
    while n > 9 and n not in (11,22,33):
        n = sum(map(int, str(n)))
    return n

def _mapped(text, table, *, reverse=False):
    s = _normal(text)
    found = [(ch, table[ch]) for ch in s if ch in table]
    total = sum(v for _,v in found)
    return {"total":total, "reduced":_reduce(total) if found else None,
            "characters":[{"character":ch,"value":v} for ch,v in found],
            "unmapped_characters":[ch for ch in s if ch not in table and not ch.isspace()],
            "digit_sequence":"".join(str(v) for _,v in found),
            "reading_order":"right-to-left" if reverse else "left-to-right"}

def hebrew_gematria(name):
    result = _mapped(name, HEBREW, reverse=True)
    result.update({"system":"Hebrew Gematria — Mispar Hechrechi",
        "method":"Absolute-value gematria; final letter forms retain their ordinary values.",
        "caveat":"This is a letter-value calculation, not a claim about a person's character or fate."})
    return result

def greek_isopsephy(name):
    result = _mapped(name.lower(), GREEK)
    result.update({"system":"Greek Isopsephy — Milesian/Ionic alphabetic numerals",
        "method":"Greek alphabetic numeral values including stigma/digamma (6), koppa (90), sampi (900).",
        "caveat":"Accents and breathing marks are ignored; archaic numeral characters must be entered explicitly when intended."})
    return result

def bengali_katapayadi(name):
    result = _mapped(name, KATAPAYADI_BENGALI)
    result.update({"system":"Bengali-script Katapayadi encoding",
        "method":"Historical Katapayadi consonant-to-digit convention adapted to Bengali letter forms; vowels and vowel signs are ignored. Conjuncts contribute their consonants.",
        "caveat":"Katapayadi encodes syllables/words as numbers; it is not a universally accepted Bengali name numerology or destiny system."})
    return result

def sanskrit_katapayadi(name):
    result = _mapped(name, KATAPAYADI_DEVANAGARI)
    result.update({"system":"Sanskrit/Devanagari Katapayadi encoding",
        "method":"Traditional Sanskrit Katapayadi consonant-to-digit convention; vowels and vowel signs are ignored. Conjuncts contribute their consonants.",
        "caveat":"Traditional Katapayadi number reading commonly reverses the resulting digit sequence ( अंकानां वामतो गतिः ); both raw sequence and reversed sequence are exposed."})
    seq = result["digit_sequence"]
    result["katapayadi_reading"] = seq[::-1] if seq else ""
    result["katapayadi_integer"] = int(seq[::-1]) if seq else None
    return result

# Explicit system-to-remedy association. Only Indian Ank Jyotish has a
# commonly used number–graha correspondence here. Other traditions receive
# low-risk reflective practices, never fabricated planet/yantra prescriptions.
INDIAN_NUMBER_LORDS = {1:"Sun",2:"Moon",3:"Jupiter",4:"Rahu",5:"Mercury",
                       6:"Venus",7:"Ketu",8:"Saturn",9:"Mars"}
INDIAN_NUMBER_PRACTICES = {
 1:"Sunday gratitude, leadership through service, and a steady morning routine.",
 2:"Monday reflection, emotional steadiness, hydration and care for family bonds.",
 3:"Thursday study, teaching, generosity and ethical mentorship.",
 4:"Organising routines, patient problem-solving and avoiding impulsive risk.",
 5:"Wednesday learning, clear communication and careful budgeting.",
 6:"Friday appreciation, artistic practice and respectful relationship care.",
 7:"Quiet study, meditation and time in nature without isolation.",
 8:"Saturday service, disciplined planning and fair treatment of workers.",
 9:"Tuesday constructive physical activity, courage with restraint and charitable service.",
}
def numerology_remedy_guidance(numerology):
    """Return tradition-bounded, optional guidance with auditable number basis."""
    source = (numerology or {}).get("Indian Ank Jyotish (birth-number layer)", {})
    numbers = []
    for key in ("moolank","bhagyank"):
        n = source.get(key)
        if isinstance(n,int) and 1 <= n <= 9:
            numbers.append({"basis":key,"number":n,"planet":INDIAN_NUMBER_LORDS[n],
                            "practice":INDIAN_NUMBER_PRACTICES[n]})
    unique = []
    seen = set()
    for row in numbers:
        if row["number"] not in seen:
            unique.append(row); seen.add(row["number"])
    return {
      "indian_ank_jyotish":unique,
      "other_systems_note":"Hebrew Gematria and Greek Isopsephy do not have one universally accepted personal-number-to-planet remedy table. Bengali/Sanskrit Katapayadi is an encoding system, not a remedy tradition. No planet, gemstone, yantra or mantra is assigned from these totals.",
      "low_cost_guidance":"Treat practices as optional cultural reflection. Prefer free, non-harmful actions; do not buy gemstones, perform risky fasts, stop treatment, or make financial decisions based on a number."
    }
