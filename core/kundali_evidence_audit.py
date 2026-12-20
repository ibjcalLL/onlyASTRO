"""Require calculated, interpreted and uncertainty evidence to remain distinguishable."""
ALLOWED={"calculated_placement","traditional_interpretation","uncertainty","not_assessed"}
def audit_evidence_coverage(items,require_uncertainty=True):
 errors=[]
 if not isinstance(items,(list,tuple)): return {"valid":False,"errors":["Evidence must be a sequence."]}
 kinds=set()
 for index,item in enumerate(items):
  if not isinstance(item,dict): errors.append(f"Evidence {index} must be a mapping."); continue
  kind=item.get("kind")
  if kind not in ALLOWED: errors.append(f"Evidence {index} has unsupported kind."); continue
  kinds.add(kind)
  if not isinstance(item.get("statement"),str) or not item["statement"].strip(): errors.append(f"Evidence {index} has no statement.")
  if kind=="traditional_interpretation" and not str(item.get("convention") or "").strip(): errors.append(f"Evidence {index} lacks a named convention.")
 if "calculated_placement" not in kinds: errors.append("Calculated placement evidence is absent.")
 if require_uncertainty and "uncertainty" not in kinds: errors.append("Uncertainty evidence is absent.")
 return {"valid":not errors,"errors":errors,"evidence_kinds":sorted(kinds)}
