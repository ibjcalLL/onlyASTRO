"""Bengali orthographic sequence diagnostics (not glyph substitution)."""
from dataclasses import dataclass
from core.unicode_text import normalize_unicode


VIRAMA = "\u09cd"
RA = "\u09b0"
YA = "\u09af"


@dataclass(frozen=True)
class BengaliSequence:
    text: str
    kind: str
    start: int
    end: int


def analyse_bengali_sequences(value):
    """Identify common Bengali reph, ra-phala and ya-phala code-point patterns."""
    text = normalize_unicode(value)
    found = []
    index = 0
    while index < len(text):
        # Reph: র্ followed by a Bengali consonant. HarfBuzz positions the
        # reph according to the selected font's OpenType rules.
        if (text[index:index + 2] == RA + VIRAMA and index + 2 < len(text)
                and "\u0995" <= text[index + 2] <= "\u09b9"):
            found.append(BengaliSequence(text[index:index + 3], "reph", index, index + 3))
            index += 3
            continue
        # Post-base phala forms: consonant + virama + র/য.
        if (index + 2 < len(text) and "\u0995" <= text[index] <= "\u09b9"
                and text[index + 1] == VIRAMA and text[index + 2] in (RA, YA)):
            kind = "ra_phala" if text[index + 2] == RA else "ya_phala"
            found.append(BengaliSequence(text[index:index + 3], kind, index, index + 3))
            index += 3
            continue
        index += 1
    return tuple(found)
