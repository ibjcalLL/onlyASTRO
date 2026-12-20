"""Audit chronological continuity and nested periods in Vimshottari output."""
from datetime import datetime
def _dt(value):
 if not isinstance(value,str): raise ValueError("period timestamps must be ISO strings")
 parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
 if parsed.tzinfo is None: raise ValueError("period timestamps must be timezone-aware")
 return parsed
def audit_vimshottari_timeline(timeline):
 periods=timeline.get("mahadashas") if isinstance(timeline,dict) else None
 errors=[]
 if not isinstance(periods,list) or not periods: return {"valid":False,"errors":["Mahadasha list is missing or empty."]}
 previous_end=None
 for i,period in enumerate(periods):
  try:
   start,end=_dt(period["start_utc"]),_dt(period["end_utc"])
   if end<=start: errors.append(f"Mahadasha {i} has non-positive duration.")
   if previous_end is not None and start!=previous_end: errors.append(f"Mahadasha {i} is not contiguous.")
   previous_end=end
   antars=period.get("antardashas",[])
   if not isinstance(antars,list) or not antars: errors.append(f"Mahadasha {i} has no Antardasha periods."); continue
   antar_end=None
   for j,antar in enumerate(antars):
    a,b=_dt(antar["start_utc"]),_dt(antar["end_utc"])
    if b<=a: errors.append(f"Antardasha {i}.{j} has non-positive duration.")
    if antar_end is not None and a!=antar_end: errors.append(f"Antardasha {i}.{j} is not contiguous.")
    antar_end=b
   if antars and (_dt(antars[0]["start_utc"])!=start or antar_end!=end): errors.append(f"Antardashas do not cover Mahadasha {i}.")
  except (KeyError,TypeError,ValueError) as exc: errors.append(f"Mahadasha {i}: {exc}")
 return {"valid":not errors,"errors":errors,"mahadasha_count":len(periods)}
