"""Sanskrit mantra script transcription (not semantic translation).

The mantra catalogue's Devanagari text is authoritative. This module only
transcribes that same Sanskrit text into Bengali script. Roman text is kept
as the catalogue's reviewed Roman transliteration; report translation lives
in core.output_localization and is deliberately independent.
"""
from core.unicode_text import normalize_unicode
from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate


def transcribe_sanskrit_to_bengali(text):
    """Transcribe Sanskrit Devanagari into Bengali script without translation."""
    source = normalize_unicode(str(text or ""))
    if not source:
        return ""
    bengali = transliterate(source, sanscript.DEVANAGARI, sanscript.BENGALI)
    # Preserve the catalogue's established Bengali spelling for this common
    # devotional name; this is orthographic normalization, not translation.
    bengali = bengali.replace("শিবায", "শিবায়")
    return normalize_unicode(bengali)
