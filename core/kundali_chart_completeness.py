"""Audit required astronomical and traditional chart output fields."""
CLASSICAL=("Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn")
NODES=("Rahu","Ketu")
def audit_chart_completeness(chart):
 errors=[]
 if not isinstance(chart,dict): return {"valid":False,"errors":["Chart must be a mapping."]}
 positions=chart.get("positions")
 if not isinstance(positions,dict): errors.append("Planetary positions mapping missing.")
 else:
  for name in CLASSICAL+NODES:
   value=positions.get(name)
   if isinstance(value,bool) or not isinstance(value,(int,float)) or not 0<=value<360: errors.append(f"{name} longitude missing or outside [0,360).")
 for key in ("ascendant","ayanamsa"):
  value=chart.get(key)
  if isinstance(value,bool) or not isinstance(value,(int,float)): errors.append(f"{key} missing or non-numeric.")
 systems=chart.get("systems")
 if not isinstance(systems,dict): errors.append("Chart systems mapping missing.")
 return {"valid":not errors,"errors":errors,"classical_planets":len(CLASSICAL),"nodes":len(NODES)}
