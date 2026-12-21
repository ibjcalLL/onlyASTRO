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
    return normalize_unicode(
        transliterate(source, sanscript.DEVANAGARI, sanscript.BENGALI)
    )
