"""Release-facing completeness audit; incomplete inputs never become a pass."""
REQUIRED=("birth_data_validated","convention_selected","ashtakoota_or_porutham","manglik_assessed","d1_d9_reviewed","seventh_house_reviewed","limitations_disclosed","source_provenance_available")
def audit_matching_report(report):
 if not isinstance(report,dict): raise ValueError("report must be a mapping")
 missing=[key for key in REQUIRED if report.get(key) is not True]
 return {"complete":not missing,"missing":missing,"status":"ready_for_review" if not missing else "incomplete","automatic_marriage_recommendation":False}
