"""Simple deterministic search over the local remedy catalogue."""
def search_remedy_entries(query, yantras, mantras):
    term = str(query or "").strip().casefold()
    if not term:
        return {"yantras": list(yantras), "mantras": list(mantras)}
    def matches(entry):
        return term in " ".join(str(value) for value in entry.values() if isinstance(value, str)).casefold()
    return {"yantras": [entry for entry in yantras if matches(entry)], "mantras": [entry for entry in mantras if matches(entry)]}
