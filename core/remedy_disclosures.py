"""User-facing scope and safety disclosures for traditional remedy guidance."""

REMEDY_SCOPE_DISCLOSURE = (
    "This is a curated reference, not an exhaustive catalogue of every regional "
    "or lineage-specific form. Spellings, pronunciation and procedures can vary."
)
REMEDY_SAFETY_DISCLOSURE = (
    "Spiritual practices do not guarantee outcomes and do not replace medical, "
    "legal, financial or other professional care."
)
ADVANCED_PRACTICE_DISCLOSURE = (
    "Advanced tantric rites, mantra initiation and formal yantra installation "
    "require qualified tradition-specific guidance."
)


def remedy_disclosures():
    return (REMEDY_SCOPE_DISCLOSURE, REMEDY_SAFETY_DISCLOSURE, ADVANCED_PRACTICE_DISCLOSURE)
