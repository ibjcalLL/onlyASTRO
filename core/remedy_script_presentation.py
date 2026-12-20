"""Presentation order for multilingual mantra text in the remedy catalogue."""

MANTRA_SCRIPT_ORDER = (
    ("SANSKRIT (DEVANAGARI)", "sanskrit"),
    ("BENGALI SCRIPT", "bengali"),
    ("ENGLISH ROMAN TRANSLITERATION", "roman"),
)


def ordered_mantra_presentations(entry):
    """Return the required three presentations, preserving source wording."""
    if not isinstance(entry, dict):
        raise TypeError("mantra entry must be a mapping")
    return tuple((label, entry.get(key, "")) for label, key in MANTRA_SCRIPT_ORDER)
