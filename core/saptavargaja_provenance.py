"""Source provenance wrapper for Saptavargaja Bala classified inputs.

The underlying score engine accepts dignity labels. This module makes the
origin and convention of those labels explicit without claiming to derive
varga placements or friendship relationships.
"""
from core.saptavargaja_bala import calculate_saptavargaja_bala


def calculate_saptavargaja_bala_with_provenance(
    classifications, *, convention, source_reference, classification_method
):
    """Calculate Saptavargaja scores and attach auditable input provenance."""
    for field, value in (
        ("convention", convention),
        ("source_reference", source_reference),
        ("classification_method", classification_method),
    ):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} must be a non-empty string.")
    result = calculate_saptavargaja_bala(classifications)
    result["provenance"] = {
        "convention": convention.strip(),
        "source_reference": source_reference.strip(),
        "classification_method": classification_method.strip(),
        "input_boundary": (
            "Seven-varga dignity labels were supplied by the caller; this "
            "function does not derive divisional placements or relationships."
        ),
    }
    result["status"] = "classified_input_aggregation_with_provenance"
    return result
