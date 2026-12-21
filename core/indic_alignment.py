"""Deterministic Unicode-level analysis for Bengali and Devanagari text.

This module describes code points and grapheme-like shaping clusters without
rewriting text or attempting to synthesize glyphs. Actual glyph substitution
and positioning remain the responsibility of Android/HarfBuzz.
"""
from dataclasses import dataclass
import unicodedata

from core.unicode_text import normalize_unicode


SCRIPT_RANGES = {
    "Bengali": (0x0980, 0x09FF),
    "Devanagari": (0x0900, 0x097F),
}
VIRAMA = {"Bengali": 0x09CD, "Devanagari": 0x094D}


@dataclass(frozen=True)
class IndicCodepoint:
    character: str
    codepoint: int
    name: str
    script: str | None
    category: str
    role: str
    combining_class: int


@dataclass(frozen=True)
class IndicCluster:
    text: str
    start: int
    end: int
    script: str | None
    codepoints: tuple


def script_of(character):
    code = ord(character)
    for script, (start, end) in SCRIPT_RANGES.items():
        if start <= code <= end:
            return script
    return None


def _role(script, char):
    if script is None:
        return "neutral"
    code = ord(char)
    if code == VIRAMA[script]:
        return "virama"
    if unicodedata.category(char) in ("Mn", "Mc"):
        if script == "Bengali" and code in (0x09BF, 0x09C7, 0x09C8):
            return "prebase_or_split_vowel_sign"
        if script == "Devanagari" and code in (0x093F,):
            return "prebase_vowel_sign"
        if unicodedata.category(char) == "Mc":
            return "spacing_vowel_sign"
        return "combining_mark"
    if script == "Bengali" and code in (0x09B0,):
        return "ra_base"
    if script == "Devanagari" and code in (0x0930,):
        return "ra_base"
    if char in ("র", "र"):
        return "ra_base"
    return "base_or_other"


def analyse_codepoints(value):
    """Return immutable Unicode facts; never transliterates or alters spelling."""
    text = normalize_unicode(value)
    result = []
    for char in text:
        script = script_of(char)
        result.append(IndicCodepoint(
            character=char,
            codepoint=ord(char),
            name=unicodedata.name(char, "UNNAMED"),
            script=script,
            category=unicodedata.category(char),
            role=_role(script, char),
            combining_class=unicodedata.combining(char),
        ))
    return tuple(result)


def grapheme_clusters(value):
    """Group marks, joiners and virama-linked consonants without reordering.

    This conservative segmentation is for alignment diagnostics only. It is
    not a replacement for UAX #29 or the shaping engine's syllable analysis.
    Offsets are Python string indices, not UTF-16 offsets.
    """
    text = normalize_unicode(value)
    if not text:
        return tuple()
    clusters = []
    start = 0
    current_script = script_of(text[0])
    index = 1
    while index < len(text):
        char = text[index]
        previous = text[index - 1]
        script = script_of(char)
        category = unicodedata.category(char)
        join = (
            category.startswith("M")
            or char in ("\u200c", "\u200d")
            or previous in ("\u200c", "\u200d")
            or (ord(previous) in VIRAMA.values() and script is not None)
            or (script is None and char.isspace() is False and category.startswith("C"))
        )
        if not join:
            clusters.append(_make_cluster(text, start, index, current_script))
            start = index
            current_script = script
        elif current_script is None and script is not None:
            current_script = script
        index += 1
    clusters.append(_make_cluster(text, start, len(text), current_script))
    return tuple(clusters)


def _make_cluster(text, start, end, script):
    part = text[start:end]
    return IndicCluster(
        text=part,
        start=start,
        end=end,
        script=script,
        codepoints=tuple(analyse_codepoints(part)),
    )


def alignment_report(value):
    """Return a JSON-friendly diagnostic report for script alignment tests."""
    text = normalize_unicode(value)
    clusters = grapheme_clusters(text)
    return {
        "normalized_text": text,
        "cluster_count": len(clusters),
        "clusters": [
            {
                "text": item.text,
                "start": item.start,
                "end": item.end,
                "script": item.script,
                "roles": [cp.role for cp in item.codepoints],
                "codepoints": [f"U+{cp.codepoint:04X}" for cp in item.codepoints],
            }
            for item in clusters
        ],
    }
