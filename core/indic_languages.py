"""Unicode and script registry for India's 22 Scheduled Languages.

Fonts are grouped by writing system: languages sharing a script share a font.
A language may list multiple scripts where official/commonly used writing
systems differ. UTF-8 is the storage/transport encoding; shaping is delegated
to Android TextView/HarfBuzz and the PDF renderer embeds the matching TTF.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class LanguageSpec:
    code: str
    english_name: str
    native_name: str
    scripts: tuple
    primary_script: str


LANGUAGES = {
    "as": LanguageSpec("as", "Assamese", "অসমীয়া", ("Bengali",), "Bengali"),
    "bn": LanguageSpec("bn", "Bengali", "বাংলা", ("Bengali",), "Bengali"),
    "brx": LanguageSpec("brx", "Bodo", "बर'", ("Devanagari",), "Devanagari"),
    "doi": LanguageSpec("doi", "Dogri", "डोगरी", ("Devanagari",), "Devanagari"),
    "gu": LanguageSpec("gu", "Gujarati", "ગુજરાતી", ("Gujarati",), "Gujarati"),
    "hi": LanguageSpec("hi", "Hindi", "हिन्दी", ("Devanagari",), "Devanagari"),
    "kn": LanguageSpec("kn", "Kannada", "ಕನ್ನಡ", ("Kannada",), "Kannada"),
    "ks": LanguageSpec("ks", "Kashmiri", "कॉशुर", ("Arabic", "Devanagari"), "Arabic"),
    "kok": LanguageSpec("kok", "Konkani", "कोंकणी", ("Devanagari",), "Devanagari"),
    "mai": LanguageSpec("mai", "Maithili", "मैथिली", ("Devanagari",), "Devanagari"),
    "ml": LanguageSpec("ml", "Malayalam", "മലയാളം", ("Malayalam",), "Malayalam"),
    "mni": LanguageSpec("mni", "Manipuri", "মৈতৈলোন্", ("MeeteiMayek", "Bengali"), "MeeteiMayek"),
    "mr": LanguageSpec("mr", "Marathi", "मराठी", ("Devanagari",), "Devanagari"),
    "ne": LanguageSpec("ne", "Nepali", "नेपाली", ("Devanagari",), "Devanagari"),
    "or": LanguageSpec("or", "Odia", "ଓଡ଼ିଆ", ("Oriya",), "Oriya"),
    "pa": LanguageSpec("pa", "Punjabi", "ਪੰਜਾਬੀ", ("Gurmukhi",), "Gurmukhi"),
    "sa": LanguageSpec("sa", "Sanskrit", "संस्कृतम्", ("Devanagari",), "Devanagari"),
    "sat": LanguageSpec("sat", "Santali", "ᱥᱟᱱᱛᱟᱲᱤ", ("OlChiki",), "OlChiki"),
    "sd": LanguageSpec("sd", "Sindhi", "سنڌي", ("Arabic", "Devanagari"), "Arabic"),
    "ta": LanguageSpec("ta", "Tamil", "தமிழ்", ("Tamil",), "Tamil"),
    "te": LanguageSpec("te", "Telugu", "తెలుగు", ("Telugu",), "Telugu"),
    "ur": LanguageSpec("ur", "Urdu", "اردو", ("Arabic",), "Arabic"),
}

FONT_FILES = {
    "Latin": "NotoSans.ttf",
    "Arabic": "NotoSansArabic.ttf",
    "Bengali": "NotoSansBengali.ttf",
    "Devanagari": "NotoSansDevanagari.ttf",
    "Gujarati": "NotoSansGujarati.ttf",
    "Gurmukhi": "NotoSansGurmukhi.ttf",
    "Kannada": "NotoSansKannada.ttf",
    "Malayalam": "NotoSansMalayalam.ttf",
    "MeeteiMayek": "NotoSansMeeteiMayek.ttf",
    "OlChiki": "NotoSansOlChiki.ttf",
    "Oriya": "NotoSansOriya.ttf",
    "Tamil": "NotoSansTamil.ttf",
    "Telugu": "NotoSansTelugu.ttf",
    "Sanskrit": "TiroDevanagariSanskrit.ttf",
}

# Compact Noto UI cuts are recommended for app controls. Where Noto does not
# publish a UI cut for a script, the document font remains the fallback.
UI_FONT_FILES = {
    "Arabic": "NotoSansArabicUI.ttf",
    "Bengali": "HindSiliguri-Regular.ttf",
    "Devanagari": "NotoSansDevanagariUI.ttf",
    "Gujarati": "NotoSansGujaratiUI.ttf",
    "Gurmukhi": "NotoSansGurmukhiUI.ttf",
    "Kannada": "NotoSansKannadaUI.ttf",
    "Malayalam": "NotoSansMalayalamUI.ttf",
    "Oriya": "NotoSansOriyaUI.ttf",
    "Tamil": "NotoSansTamilUI.ttf",
    "Telugu": "NotoSansTeluguUI.ttf",
}
SYMBOL_FONT_FILE = "NotoSansSymbols2.ttf"

# Optional script-appropriate Bengali and Devanagari typefaces.
ALTERNATE_FONT_FILES = {
    "Bengali": {
        "Hind Siliguri": "HindSiliguri-Regular.ttf",
        "Noto Sans Bengali": "NotoSansBengali.ttf",
        "Baloo Da 2": "BalooDa2.ttf",
    },
    "Devanagari": {
        "Noto Sans Devanagari": "NotoSansDevanagari.ttf",
        "Tiro Devanagari Sanskrit": "TiroDevanagariSanskrit.ttf",
        "Noto Serif Devanagari": "NotoSerifDevanagari.ttf",
        "Mukta": "Mukta-Regular.ttf",
    },
    "Gujarati": {
        "Noto Sans Gujarati": "NotoSansGujarati.ttf",
        "Mukta Vaani": "MuktaVaani-Regular.ttf",
    },
    "Gurmukhi": {
        "Noto Sans Gurmukhi": "NotoSansGurmukhi.ttf",
        "Mukta Mahee": "MuktaMahee-Regular.ttf",
    },
    "Tamil": {
        "Noto Sans Tamil": "NotoSansTamil.ttf",
        "Mukta Malar": "MuktaMalar-Regular.ttf",
    },
}

# Unicode block ranges used for script detection; combining marks are included.
SCRIPT_RANGES = {
    "Arabic": ((0x0600, 0x06FF), (0x0750, 0x077F), (0x0870, 0x089F), (0x08A0, 0x08FF)),
    "Bengali": ((0x0980, 0x09FF),),
    "Devanagari": ((0x0900, 0x097F), (0x1CD0, 0x1CFF), (0xA8E0, 0xA8FF)),
    "Gujarati": ((0x0A80, 0x0AFF),),
    "Gurmukhi": ((0x0A00, 0x0A7F),),
    "Kannada": ((0x0C80, 0x0CFF),),
    "Malayalam": ((0x0D00, 0x0D7F),),
    "MeeteiMayek": ((0xAAE0, 0xAAFF), (0xABC0, 0xABFF)),
    "OlChiki": ((0x1C50, 0x1C7F),),
    "Oriya": ((0x0B00, 0x0B7F),),
    "Tamil": ((0x0B80, 0x0BFF),),
    "Telugu": ((0x0C00, 0x0C7F),),
}


def detect_scripts(value):
    found = []
    for script, ranges in SCRIPT_RANGES.items():
        if any(start <= ord(char) <= end for char in str(value or "") for start, end in ranges):
            found.append(script)
    return tuple(found)


def font_for_text(value, language_code=None):
    """Return the preferred bundled font filename for text or a language."""
    if language_code == "sa" and detect_scripts(value) and "Devanagari" in detect_scripts(value):
        return FONT_FILES["Sanskrit"]
    scripts = detect_scripts(value)
    if scripts:
        return FONT_FILES.get(scripts[0], FONT_FILES["Latin"])
    if language_code in LANGUAGES:
        return FONT_FILES[LANGUAGES[language_code].primary_script]
    return FONT_FILES["Latin"]


def script_runs(value):
    """Return contiguous (start, end, script) runs for mixed-script text.

    Offsets are Python string indices. Combining marks remain attached to the
    preceding script run so callers do not split Indic grapheme sequences.
    Neutral punctuation and whitespace are omitted from the returned runs.
    """
    import unicodedata

    text = str(value or "")
    runs = []
    current_script = None
    run_start = None
    for index, char in enumerate(text):
        codepoint = ord(char)
        script = next(
            (name for name, ranges in SCRIPT_RANGES.items()
             if any(start <= codepoint <= end for start, end in ranges)),
            None,
        )
        if unicodedata.category(char).startswith("M") and current_script:
            script = current_script
        if script is None:
            if current_script is not None:
                runs.append((run_start, index, current_script))
                current_script = None
                run_start = None
            continue
        if script != current_script:
            if current_script is not None:
                runs.append((run_start, index, current_script))
            current_script = script
            run_start = index
    if current_script is not None:
        runs.append((run_start, len(text), current_script))
    return tuple(runs)
