"""Data-integrity audit for the educational remedy catalogue."""
from core.remedy_catalog import YANTRAS, MANTRAS


def audit_remedy_catalogue():
    errors = []
    for kind, entries, fields in (
        ("yantra", YANTRAS, ("name", "purpose", "use", "process")),
        ("mantra", MANTRAS, ("name", "sanskrit", "bengali", "hindi", "roman", "purpose", "use", "process")),
    ):
        names = set()
        for index, entry in enumerate(entries):
            if not isinstance(entry, dict):
                errors.append(f"{kind}[{index}] must be a mapping.")
                continue
            for field in fields:
                if not isinstance(entry.get(field), str) or not entry[field].strip():
                    errors.append(f"{kind}[{index}] missing non-empty {field}.")
            name = entry.get("name")
            if isinstance(name, str):
                if name.casefold() in names:
                    errors.append(f"Duplicate {kind} name: {name}.")
                names.add(name.casefold())
    return {"valid": not errors, "errors": errors, "yantra_count": len(YANTRAS), "mantra_count": len(MANTRAS)}
