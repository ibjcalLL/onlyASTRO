"""Validation for the comparative three-stream by four-purpose mantra matrix."""

EXPECTED_CATEGORIES = ("Vaidika (Vedic) Mantras", "Tāntrika Mantras", "Paurāṇika Mantras")
EXPECTED_PURPOSES = ("Mokṣa / Ādhyātmika Mantras", "Śāntika & Pauṣṭika Mantras", "Kāmya Mantras", "Ṣaṭkarma Mantras")


def validate_classification_matrix(rows):
    errors = []
    pairs = []
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            errors.append(f"row[{index}] must be a mapping")
            continue
        category, purpose = row.get("category"), row.get("purpose")
        if category not in EXPECTED_CATEGORIES:
            errors.append(f"row[{index}] has unknown category")
        if purpose not in EXPECTED_PURPOSES:
            errors.append(f"row[{index}] has unknown purpose")
        pairs.append((category, purpose))
        for field in ("examples", "scope", "procedure"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                errors.append(f"row[{index}].{field} must be non-empty text")
    expected = {(category, purpose) for category in EXPECTED_CATEGORIES for purpose in EXPECTED_PURPOSES}
    if len(pairs) != len(set(pairs)):
        errors.append("classification matrix contains duplicate category-purpose pairs")
    if set(pairs) != expected:
        errors.append("classification matrix does not cover all twelve category-purpose pairs")
    return errors
