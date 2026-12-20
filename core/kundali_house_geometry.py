"""Validate cyclic house-cusp geometry without changing house-system results."""
import math
def validate_house_cusps(cusps):
 if not isinstance(cusps,(list,tuple)) or len(cusps)!=12: return {"valid":False,"errors":["Exactly twelve house cusps are required."]}
 values=[]
 for index,value in enumerate(cusps):
  if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(float(value)): return {"valid":False,"errors":[f"Cusp {index+1} must be finite."]}
  values.append(float(value)%360)
 gaps=[(values[(i+1)%12]-values[i])%360 for i in range(12)]
 errors=[]
 if any(gap<=1e-8 for gap in gaps): errors.append("House cusps must be distinct.")
 if abs(sum(gaps)-360.0)>1e-6: errors.append("House cusp cycle must span 360 degrees.")
 return {"valid":not errors,"errors":errors,"gaps_degrees":gaps}
