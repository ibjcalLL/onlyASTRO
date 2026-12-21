"""Geometry audit for twelve ordered Bhava cusps."""
import math
def audit_bhava_cusps(cusps,minimum_span=0.01,maximum_span=90.0):
    if not isinstance(cusps,(list,tuple)) or len(cusps)!=12: raise ValueError("exactly twelve cusps required")
    if any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(float(x)) for x in cusps): raise ValueError("cusps must be finite numbers")
    if not 0<minimum_span<maximum_span<=180: raise ValueError("invalid span bounds")
    v=[float(x)%360 for x in cusps]
    spans=[(v[(i+1)%12]-v[i])%360 for i in range(12)]
    bad=[{"house":i+1,"span":s} for i,s in enumerate(spans) if s<minimum_span or s>maximum_span]
    return {"status":"valid" if not bad and abs(sum(spans)-360)<1e-7 else "invalid","spans":spans,"invalid_spans":bad,"total_degrees":sum(spans)}
