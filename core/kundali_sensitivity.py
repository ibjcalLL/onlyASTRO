"""Compare chart snapshots for birth-time sensitivity; not a confidence estimate."""
import math
def compare_kundali_chart_snapshots(first,second):
    if not isinstance(first,dict) or not isinstance(second,dict): raise ValueError("Both chart snapshots must be mappings.")
    def finite(value,label):
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(float(value)): raise ValueError(f"{label} must be finite.")
        return float(value)
    a=finite(first.get("ascendant"),"Ascendant"); b=finite(second.get("ascendant"),"Ascendant")
    if not 0 <= a < 360 or not 0 <= b < 360: raise ValueError("Ascendant longitude must be in [0, 360).")
    def moon(chart):
        p=chart.get("positions"); return finite(p.get("Moon") if isinstance(p,dict) else None,"Moon longitude")
    m1,m2=moon(first),moon(second)
    if not 0 <= m1 < 360 or not 0 <= m2 < 360: raise ValueError("Moon longitude must be in [0, 360).")
    ad=abs((a-b+180)%360-180); md=abs((m1-m2+180)%360-180)
    return {"ascendant_delta_degrees":round(ad,8),"moon_delta_degrees":round(md,8),"ascendant_sign_changed":int(a//30)!=int(b//30),"moon_sign_changed":int(m1//30)!=int(m2//30),"interpretation":"Sensitivity comparison only; not a confidence estimate."}
