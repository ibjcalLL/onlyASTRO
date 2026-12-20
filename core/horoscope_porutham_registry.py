"""Explicit, auditable registry for traditional Porutham checks."""
from dataclasses import dataclass

@dataclass(frozen=True)
class PoruthamRule:
    key: str
    label: str
    required_inputs: tuple[str, ...]
    status: str = "implemented"
    tradition: str = "South Indian"

RULES = (
    PoruthamRule("dina", "Dina", ("bride_nakshatra", "groom_nakshatra")),
    PoruthamRule("gana", "Gana", ("bride_gana", "groom_gana")),
    PoruthamRule("yoni", "Yoni", ("bride_yoni", "groom_yoni")),
    PoruthamRule("rasi", "Rasi", ("bride_rasi", "groom_rasi")),
    PoruthamRule("rajju", "Rajju", ("bride_nakshatra", "groom_nakshatra")),
    PoruthamRule("vedha", "Vedha", ("bride_nakshatra", "groom_nakshatra")),
    PoruthamRule("mahendra", "Mahendra", ("bride_nakshatra", "groom_nakshatra")),
    PoruthamRule("stree_deergha", "Stree Deergha", ("bride_nakshatra", "groom_nakshatra")),
)

def porutham_rule_registry():
    return tuple({"key": r.key, "label": r.label, "required_inputs": r.required_inputs,
                  "status": r.status, "tradition": r.tradition} for r in RULES)

def validate_porutham_results(results):
    if not isinstance(results, dict):
        raise ValueError("results must be a mapping")
    known = {r.key for r in RULES}
    unknown = set(results) - known
    if unknown:
        raise ValueError(f"unknown Porutham rules: {sorted(unknown)}")
    return {r.key: results.get(r.key, {"status": "not_assessed"}) for r in RULES}
