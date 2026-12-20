"""Deterministic integrity checks for the curated remedy catalogue."""

REQUIRED_YANTRA_FIELDS = ("name", "diagram_type", "purpose", "use", "process")
REQUIRED_MANTRA_FIELDS = ("name", "sanskrit", "bengali", "roman", "purpose", "use", "process")


def validate_catalogue(yantras, mantras):
    """Return human-readable integrity errors without changing source entries."""
    errors = []
    for label, entries, required in (
        ("yantra", yantras, REQUIRED_YANTRA_FIELDS),
        ("mantra", mantras, REQUIRED_MANTRA_FIELDS),
    ):
        if not isinstance(entries, (list, tuple)):
            errors.append(f"{label} catalogue must be a list or tuple")
            continue
        names = set()
        for index, entry in enumerate(entries):
            prefix = f"{label}[{index}]"
            if not isinstance(entry, dict):
                errors.append(f"{prefix} must be a mapping")
                continue
            for field in required:
                value = entry.get(field)
                if not isinstance(value, str) or not value.strip():
                    errors.append(f"{prefix}.{field} must be non-empty text")
            name = entry.get("name")
            if isinstance(name, str) and name.strip():
                normalized = name.strip().casefold()
                if normalized in names:
                    errors.append(f"{prefix}.name is duplicated: {name.strip()}")
                names.add(normalized)
    return errors
