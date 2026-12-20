"""Structural audit helpers for the selected Ashtakoota matching convention."""
from core.horoscope_matching import MAX_POINTS, NAKSHATRAS, YONI_BY_NAK, YONI_ORDER, YONI_POINTS, GANA_BY_NAK, NADI_BY_NAK


def audit_ashtakoota_tables():
    errors = []
    for label, table in (("Gana", GANA_BY_NAK), ("Nadi", NADI_BY_NAK), ("Yoni", YONI_BY_NAK)):
        if set(table) != set(NAKSHATRAS):
            errors.append(f"{label} table must cover all 27 nakshatras exactly.")
    if len(YONI_POINTS) != len(YONI_ORDER) or any(len(row) != len(YONI_ORDER) for row in YONI_POINTS):
        errors.append("Yoni score matrix must be square and match its category order.")
    if any(not isinstance(v, (int, float)) or isinstance(v, bool) or not 0 <= v <= 4 for row in YONI_POINTS for v in row):
        errors.append("Yoni score cells must be numeric values between 0 and 4.")
    if sum(MAX_POINTS.values()) != 36:
        errors.append("Ashtakoota maximum score must total 36.")
    return {"valid": not errors, "errors": errors, "max_score": sum(MAX_POINTS.values()), "nakshatra_count": len(NAKSHATRAS), "yoni_categories": len(YONI_ORDER)}
