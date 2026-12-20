"""Canonical Unicode text boundary helpers for JyotiSangam.

Python source, JSON, report text and clipboard content use Unicode strings;
files and byte streams are encoded/decoded explicitly as UTF-8. NFC is applied
at text boundaries so canonically equivalent sequences stay consistent.
Visual shaping remains the responsibility of Android TextView/HarfBuzz.
"""
import unicodedata

from core.indic_languages import (
    FONT_FILES,
    LANGUAGES,
    SCRIPT_RANGES,
    UI_FONT_FILES,
)


def normalize_unicode(value):
    """Return well-formed NFC Unicode text without lossy transliteration."""
    if value is None:
        return ""
    text = str(value)
    # Reject isolated surrogate code points instead of silently emitting invalid UTF-8.
    text.encode("utf-8", errors="strict")
    return unicodedata.normalize("NFC", text)


def decode_utf8(data, strip_bom=True):
    """Decode UTF-8 bytes strictly; malformed input is an explicit error."""
    if isinstance(data, str):
        return normalize_unicode(data)
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise TypeError("UTF-8 input must be text or bytes-like data.")
    raw = bytes(data)
    if strip_bom and raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    return normalize_unicode(raw.decode("utf-8", errors="strict"))


def encode_utf8(value, bom=False):
    """Encode normalized Unicode text as UTF-8 bytes, without BOM by default."""
    payload = normalize_unicode(value).encode("utf-8", errors="strict")
    return (b"\xef\xbb\xbf" + payload) if bom else payload


def script_for_char(char):
    """Detect a supported script from its Unicode code point."""
    if not char:
        return None
    code = ord(char)
    for script, ranges in SCRIPT_RANGES.items():
        if any(start <= code <= end for start, end in ranges):
            return script
    return None


def _inherited_script_targets(text):
    targets = [script_for_char(char) for char in text]
    for index, char in enumerate(text):
        if targets[index] is not None:
            continue
        category = unicodedata.category(char)
        if category.startswith("M") or ord(char) in (
            0x200C, 0x200D, 0xFE0E, 0xFE0F,
        ):
            previous = next((targets[pos] for pos in range(index - 1, -1, -1)
                             if targets[pos]), None)
            following = next((targets[pos] for pos in range(index + 1, len(text))
                              if targets[pos]), None)
            targets[index] = previous or following

    # Bind spaces and punctuation to a neighbouring script run. This keeps
    # punctuation/whitespace from splitting a grapheme sequence or font run.
    for index, char in enumerate(text):
        if targets[index] is not None:
            continue
        category = unicodedata.category(char)
        if not char.isspace() and category[0] != "P":
            continue
        previous = next((targets[pos] for pos in range(index - 1, -1, -1)
                         if targets[pos]), None)
        following = next((targets[pos] for pos in range(index + 1, len(text))
                          if targets[pos]), None)
        targets[index] = previous or following
    return targets


def script_runs(value):
    """Return script runs as (start, end, script), with UTF-16 offsets."""
    text = normalize_unicode(value)
    targets = _inherited_script_targets(text)
    runs = []
    offset = 0
    start = None
    current = None
    for index, char in enumerate(text):
        target = targets[index]
        if target != current:
            if current is not None and start is not None:
                runs.append((start, offset, current))
            current = target
            start = offset if target is not None else None
        offset += 2 if ord(char) > 0xFFFF else 1
    if current is not None and start is not None:
        runs.append((start, offset, current))
    return runs


def font_filename(script, ui=False, language_code=None):
    """Choose a bundled font filename for a script, with documented fallbacks."""
    if language_code == "sa" and script == "Devanagari":
        return FONT_FILES["Sanskrit"]
    if ui:
        return UI_FONT_FILES.get(script, FONT_FILES.get(script, FONT_FILES["Latin"]))
    return FONT_FILES.get(script, FONT_FILES["Latin"])


def language_spec(language_code):
    """Return a registered scheduled-language spec, or None for unsupported codes."""
    return LANGUAGES.get(str(language_code or "").strip().lower())
