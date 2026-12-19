"""Apply script-specific Noto UI fonts to mixed-language Kivy markup."""
import unicodedata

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

SCRIPT_RANGES = (
    ("Arabic", ((0x0600, 0x06FF), (0x0750, 0x077F), (0x08A0, 0x08FF))),
    ("Bengali", ((0x0980, 0x09FF),)),
    ("Devanagari", ((0x0900, 0x097F), (0x1CD0, 0x1CFF), (0xA8E0, 0xA8FF))),
    ("Gujarati", ((0x0A80, 0x0AFF),)),
    ("Gurmukhi", ((0x0A00, 0x0A7F),)),
    ("Kannada", ((0x0C80, 0x0CFF),)),
    ("Malayalam", ((0x0D00, 0x0D7F),)),
    ("MeeteiMayek", ((0xABC0, 0xABFF),)),
    ("OlChiki", ((0x1C50, 0x1C7F),)),
    ("Oriya", ((0x0B00, 0x0B7F),)),
    ("Tamil", ((0x0B80, 0x0BFF),)),
    ("Telugu", ((0x0C00, 0x0C7F),)),
)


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
        if char.isspace() and current:
            lookahead = index + 1
            while lookahead < len(source) and source[lookahead].isspace():
                lookahead += 1
            next_target = (_font_for_char(source[lookahead])
                           if lookahead < len(source) else None)
            if next_target == current:
                target = current
        elif ord(char) in (0x200C, 0x200D, 0xFE00, 0xFE01) and current:
            target = current
        if target != current:
            flush()
            current = target
        chunk.append(char)
        index += 1
    flush()
    return "".join(output)
