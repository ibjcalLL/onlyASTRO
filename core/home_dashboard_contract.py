"""Pure completion contract for the Home dashboard birth-details form."""

REQUIRED_BIRTH_FIELDS = ("Name", "Date", "Time", "Birthplace")


def birth_details_completion(values):
    """Return stable completion metadata without mutating the supplied mapping."""
    if not isinstance(values, dict):
        raise TypeError("values must be a dictionary")
    normalized = {key: str(values.get(key, "") or "").strip() for key in REQUIRED_BIRTH_FIELDS}
    missing = tuple(key for key in REQUIRED_BIRTH_FIELDS if not normalized[key])
    return {
        "completed": len(REQUIRED_BIRTH_FIELDS) - len(missing),
        "total": len(REQUIRED_BIRTH_FIELDS),
        "missing": missing,
        "complete": not missing,
    }
