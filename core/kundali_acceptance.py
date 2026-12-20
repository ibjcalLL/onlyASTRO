"""Acceptance checks for generated Kundali report text."""
REQUIRED_SECTIONS=("RASHI CHART","NAVAMSA CHART","PLANETARY POSITIONS","LAGNA","NAKSHATRA","VIMSHOTTARI DASHA","YOGA","BHAVA ANALYSIS")
def audit_kundali_report(report,require_all_sections=True):
    if not isinstance(report,str): raise ValueError("Kundali report must be text.")
    normalized=report.upper(); missing=[label for label in REQUIRED_SECTIONS if label not in normalized]
    disclosure=("APPROXIMATE" in normalized or "LIMITATION" in normalized)
    return {"valid":(not missing if require_all_sections else True) and disclosure,"missing_sections":missing,"method_limit_disclosed":disclosure,"section_count":len(REQUIRED_SECTIONS)-len(missing)}
