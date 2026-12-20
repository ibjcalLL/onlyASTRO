"""Seventh-house comparison data contract with explicit missing-data handling."""
def summarize_seventh_house(chart):
 if not isinstance(chart,dict): raise ValueError("chart must be a mapping")
 house,lord,venus=chart.get("seventh_house"),chart.get("seventh_lord"),chart.get("venus")
 missing=[k for k,v in (("seventh_house",house),("seventh_lord",lord),("venus",venus)) if v is None]
 return {"status":"not_assessed" if missing else "assessed","seventh_house":house,"seventh_lord":lord,"venus":venus,"missing_inputs":missing,"interpretation_status":"requires_tradition_specific_interpretation" if not missing else "not_assessed"}
def compare_seventh_houses(bride,groom):
 return {"bride":summarize_seventh_house(bride),"groom":summarize_seventh_house(groom),"joint_verdict":"not_generated_by_structural_comparison"}
