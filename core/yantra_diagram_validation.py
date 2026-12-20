"""Integrity checks for educational Yantra diagram references."""


def validate_diagram_registry(yantras, diagrams):
    errors = []
    if not isinstance(diagrams, dict):
        return ["diagram registry must be a mapping"]
    seen_types = set()
    for index, entry in enumerate(yantras):
        name = entry.get("name") if isinstance(entry, dict) else None
        diagram_type = entry.get("diagram_type") if isinstance(entry, dict) else None
        if not name:
            errors.append(f"yantra[{index}] has no name")
            continue
        if not diagram_type:
            errors.append(f"{name}: missing diagram_type")
        if name not in diagrams or not str(diagrams.get(name, "")).strip():
            errors.append(f"{name}: missing educational diagram")
        if diagram_type in seen_types:
            errors.append(f"{name}: duplicate diagram_type {diagram_type}")
        seen_types.add(diagram_type)
    return errors
