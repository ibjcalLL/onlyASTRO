"""Provenance contract for externally sourced matching reference tables."""
from dataclasses import dataclass

@dataclass(frozen=True)
class ReferenceTable:
    name: str
    tradition: str
    source: str
    version: str
    verified: bool = False

def validate_reference_table(table):
    if not isinstance(table, ReferenceTable):
        raise ValueError("table must be a ReferenceTable")
    for field in ("name", "tradition", "source", "version"):
        if not str(getattr(table, field)).strip():
            raise ValueError(f"{field} is required")
    return {"name": table.name, "tradition": table.tradition,
            "source": table.source, "version": table.version,
            "verified": bool(table.verified),
            "usable_for_final_score": bool(table.verified)}

def compare_reference_tables(left, right):
    a, b = validate_reference_table(left), validate_reference_table(right)
    return {"same_tradition": a["tradition"] == b["tradition"],
            "same_version": a["version"] == b["version"],
            "compatible": a["tradition"] == b["tradition"] and a["version"] == b["version"]}
