"""Boundary-stable Nakshatra and pada indexing for sidereal longitudes."""
import math
NAKSHATRA_SPAN=360.0/27.0
PADA_SPAN=NAKSHATRA_SPAN/4.0
def _longitude(value):
 if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(float(value)): raise ValueError("longitude must be finite")
 return float(value)%360.0
def nakshatra_pada(longitude):
 value=_longitude(longitude); nak=value/NAKSHATRA_SPAN
 nearest=round(nak)
 if abs(nak-nearest)<=1e-12: nak=float(nearest)
 index=min(26,int(nak)); within=value-index*NAKSHATRA_SPAN
 pada_ratio=within/PADA_SPAN; nearest_pada=round(pada_ratio)
 if abs(pada_ratio-nearest_pada)<=1e-12: pada_ratio=float(nearest_pada)
 pada=min(4,int(pada_ratio)+1)
 return {"nakshatra_index":index,"nakshatra_number":index+1,"pada":pada,"within_nakshatra_degrees":within}
