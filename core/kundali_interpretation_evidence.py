"""Keep Kundali placements, traditional interpretations and limitations distinct."""
ALLOWED_KINDS={"calculated_placement","traditional_interpretation","uncertainty","not_assessed"}
def make_kundali_evidence(kind,statement,convention=None,source_note=None):
    if kind not in ALLOWED_KINDS: raise ValueError("Unsupported Kundali evidence kind.")
    if not isinstance(statement,str) or not statement.strip(): raise ValueError("Evidence statement must be non-empty text.")
    if kind=="traditional_interpretation" and not convention: raise ValueError("Traditional interpretation requires its convention.")
    return {"kind":kind,"statement":statement.strip(),"convention":str(convention).strip() if convention else None,"source_note":str(source_note).strip() if source_note else None}
def validate_kundali_evidence(items):
    if not isinstance(items,(list,tuple)): raise ValueError("Kundali evidence must be a list.")
    if any(not isinstance(item,dict) for item in items): raise ValueError("Each Kundali evidence item must be a mapping.")
    return {"valid":True,"items":[make_kundali_evidence(**item) for item in items]}
