"""Deterministic, case-insensitive search over the local remedy catalogue."""
from collections.abc import Mapping


def _entry_matches(entry, term):
    """Return whether a mapping entry contains the normalized search term."""
    if not isinstance(entry, Mapping):
        return False
    searchable_text = " ".join(
        value for value in entry.values() if isinstance(value, str)
    ).casefold()
    return term in searchable_text


def search_remedy_entries(query, yantras, mantras):
    """Filter Yantra and Mantra entries without mutating the source catalogues.

    An empty query returns shallow list copies in their original order.
    """
    term = str(query or "").strip().casefold()
    yantra_entries = list(yantras)
    mantra_entries = list(mantras)

    if not term:
        return {"yantras": yantra_entries, "mantras": mantra_entries}

    return {
        "yantras": [
            entry for entry in yantra_entries if _entry_matches(entry, term)
        ],
        "mantras": [
            entry for entry in mantra_entries if _entry_matches(entry, term)
        ],
    }
