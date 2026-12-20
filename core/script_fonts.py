"""Apply script-specific Noto UI fonts to mixed-language Kivy markup."""
import unicodedata

from core.indic_languages import SCRIPT_RANGES as INDIC_SCRIPT_RANGES

SCRIPT_FONT_NAMES = {
    "Arabic": "JyotiArabic",
    "Bengali": "JyotiBengali",
    "Devanagari": "JyotiDevanagari",
    "Gujarati": "JyotiGujarati",
    "Gurmukhi": "JyotiGurmukhi",
    "Kannada": "JyotiKannada",
    "Malayalam": "JyotiMalayalam",
    "MeeteiMayek": "JyotiMeeteiMayek",
    "OlChiki": "JyotiOlChiki",
    "Oriya": "JyotiOriya",
    "Tamil": "JyotiTamil",
    "Telugu": "JyotiTelugu",
}

SCRIPT_RANGES = tuple(INDIC_SCRIPT_RANGES.items())


def _font_for_char(char):
    code = ord(char)
    for script, ranges in SCRIPT_RANGES:
        if any(start <= code <= end for start, end in ranges):
            return SCRIPT_FONT_NAMES[script]
    return None


def apply_script_fonts(value):
    """Wrap Unicode script runs while preserving existing Kivy markup."""
    source = unicodedata.normalize("NFC", str(value or ""))
    output, chunk = [], []
    current = None

    def flush():
        nonlocal chunk
        if not chunk:
            return
        rendered = "".join(chunk)
        if current:
            output.append("[font=" + current + "]" + rendered + "[/font]")
        else:
            output.append(rendered)
        chunk = []

    index = 0
    while index < len(source):
        char = source[index]
        if char == "[":
            end = source.find("]", index + 1)
            if end >= 0:
                flush()
                output.append(source[index:end + 1])
                index = end + 1
                current = None
                continue
        target = _font_for_char(char)
        category = unicodedata.category(char)

        # Combining marks, joiners and variation selectors belong to the
        # surrounding grapheme even when Unicode places them outside the
        # script's main block. Keep them in the same font run.
        if target is None and (
            category.startswith("M")
            or ord(char) in (0x200C, 0x200D, 0xFE00, 0xFE01, 0xFE02, 0xFE03, 0xFE0E, 0xFE0F)
        ):
            previous = next((_font_for_char(source[pos])
                             for pos in range(index - 1, -1, -1)
                             if _font_for_char(source[pos])), None)
            following = next((_font_for_char(source[pos])
                              for pos in range(index + 1, len(source))
                              if _font_for_char(source[pos])), None)
            target = previous or following
        elif target is None and (char.isspace() or category.startswith("P")):
            # Neutral spaces and punctuation should not split an Indic phrase.
            previous = next((_font_for_char(source[pos])
                             for pos in range(index - 1, -1, -1)
                             if _font_for_char(source[pos])), None)
            following = next((_font_for_char(source[pos])
                              for pos in range(index + 1, len(source))
                              if _font_for_char(source[pos])), None)
            target = previous or following
        if target != current:
            flush()
            current = target
        chunk.append(char)
        index += 1
    flush()
    return "".join(output)
