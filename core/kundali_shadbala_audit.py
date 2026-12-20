"""Audit six Shadbala components and their calculation provenance."""
COMPONENTS=("sthana_bala","dig_bala","kala_bala","cheshta_bala","naisargika_bala","drik_bala")
PLANETS=("Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn")
def audit_shadbala_inputs(component_values,provenance):
 errors=[]
 if not isinstance(component_values,dict): return {"valid":False,"errors":["Component values must be a mapping."]}
 for planet in PLANETS:
  values=component_values.get(planet)
  if not isinstance(values,dict): errors.append(f"{planet}: component mapping missing."); continue
  for component in COMPONENTS:
   value=values.get(component)
   if isinstance(value,bool) or not isinstance(value,(int,float)): errors.append(f"{planet}: {component} must be numeric.")
   elif component!="drik_bala" and value<0: errors.append(f"{planet}: {component} must be non-negative.")
 if not isinstance(provenance,dict): errors.append("Component provenance mapping missing.")
 else:
  for component in COMPONENTS:
   item=provenance.get(component)
   if not isinstance(item,dict) or not str(item.get("method","")).strip() or not str(item.get("source","")).strip(): errors.append(f"{component}: method and source provenance required.")
 return {"valid":not errors,"errors":errors}
