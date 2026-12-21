"""Devanagari orthographic sequence diagnostics (not glyph substitution)."""
from dataclasses import dataclass
from core.unicode_text import normalize_unicode


VIRAMA = "\u094d"
RA = "\u0930"
NUKTA = "\u093c"


@dataclass(frozen=True)
class DevanagariSequence:
    text: str
    kind: str
    start: int
    end: int


def analyse_devanagari_sequences(value):
    """Identify reph, rakar, nukta and Vedic-mark source patterns."""
    text = normalize_unicode(value)
    found = []
    index = 0
    while index < len(text):
        if (text[index:index + 2] == RA + VIRAMA and index + 2 < len(text)
                and "\u0915" <= text[index + 2] <= "\u0939"):
            found.append(DevanagariSequence(text[index:index + 3], "reph", index, index + 3))
            index += 3
            continue
        if (index + 2 < len(text) and "\u0915" <= text[index] <= "\u0939"
                and text[index + 1] == VIRAMA and text[index + 2] == RA):
            found.append(DevanagariSequence(text[index:index + 3], "rakar", index, index + 3))
            index += 3
            continue
        if text[index] == NUKTA and index > 0:
            found.append(DevanagariSequence(text[index - 1:index + 1], "nukta", index - 1, index + 1))
        elif 0x1CD0 <= ord(text[index]) <= 0x1CFF:
            found.append(DevanagariSequence(text[index], "vedic_mark", index, index + 1))
        index += 1
    return tuple(found)
