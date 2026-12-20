"""Formatting helpers for readable remedy catalogue sections."""
SECTION_ORDER = ("purpose", "use", "process")
SECTION_LABELS = {"purpose": "PURPOSE", "use": "TRADITIONAL USAGE", "process": "PERFORMING / CHANTING PROCESS"}

def remedy_sections(entry):
    if not isinstance(entry, dict):
        raise TypeError("remedy entry must be a mapping")
    return tuple((SECTION_LABELS[key], str(entry.get(key, "")).strip()) for key in SECTION_ORDER)
