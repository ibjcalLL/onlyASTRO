"""Strict validation for birth inputs before astronomical chart calculation."""
from datetime import datetime, timezone
def validate_chart_inputs(birth_utc,latitude,longitude):
 errors=[]
 if not isinstance(birth_utc,datetime): errors.append("birth_utc must be a datetime")
 elif birth_utc.tzinfo is None or birth_utc.utcoffset() is None: errors.append("birth_utc must be timezone-aware")
 elif birth_utc.utcoffset().total_seconds()!=0: errors.append("birth_utc must be normalized to UTC")
 if isinstance(latitude,bool) or not isinstance(latitude,(int,float)) or not -90<=latitude<=90: errors.append("latitude must be between -90 and 90")
 if isinstance(longitude,bool) or not isinstance(longitude,(int,float)) or not -180<=longitude<=180: errors.append("longitude must be between -180 and 180")
 if errors: raise ValueError("; ".join(errors))
 return {"birth_utc":birth_utc.astimezone(timezone.utc),"latitude":float(latitude),"longitude":float(longitude)}
