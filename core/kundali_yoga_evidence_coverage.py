"""Evidence coverage audit for traditional yoga assessments."""
def audit_yoga_evidence(assessments):
    if not isinstance(assessments,(list,tuple)): raise TypeError("assessments must be a list or tuple")
    rows=[]
    for i,item in enumerate(assessments):
        if not isinstance(item,dict): raise TypeError(f"assessment {i} must be a mapping")
        missing=[k for k in ("name","rule","source_reference") if not isinstance(item.get(k),str) or not item[k].strip()]
        factors=item.get("observed_factors")
        if not isinstance(factors,(list,tuple)) or not factors: missing.append("observed_factors")
        rows.append({"name":item.get("name"),"status":"supported" if not missing else "insufficient_evidence","missing_fields":missing})
    return {"status":"complete" if all(x["status"]=="supported" for x in rows) else "issues_found","assessment_count":len(rows),"assessments":rows}
