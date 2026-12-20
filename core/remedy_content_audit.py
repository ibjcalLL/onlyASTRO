"""Content completeness audit for Yantra and Mantra reference entries."""

def audit_remedy_content(yantras, mantras):
    findings = []
    for kind, entries in (("yantra", yantras), ("mantra", mantras)):
        for index, entry in enumerate(entries):
            name = entry.get("name", f"{kind}[{index}]") if isinstance(entry, dict) else f"{kind}[{index}]"
            for field in ("purpose", "use", "process"):
                value = entry.get(field) if isinstance(entry, dict) else None
                if not isinstance(value, str) or not value.strip():
                    findings.append({"kind": kind, "name": name, "field": field, "status": "missing"})
    return findings
