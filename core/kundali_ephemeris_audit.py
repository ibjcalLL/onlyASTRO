"""Validate geocentric ecliptic coordinate payloads and lunar node opposition."""
import math
REQUIRED=("Sun","Moon","Mercury","Venus","Mars","Jupiter","Saturn","Uranus","Neptune","Pluto","Rahu","Ketu")
def audit_ephemeris_coordinates(coordinates):
 errors=[]
 if not isinstance(coordinates,dict): return {"valid":False,"errors":["Coordinates must be a mapping."]}
 for body in REQUIRED:
  item=coordinates.get(body)
  if not isinstance(item,dict): errors.append(f"{body}: coordinate mapping missing."); continue
  for field,low,high in (("longitude_deg",0,360),("latitude_deg",-90,90)):
   value=item.get(field)
   if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(float(value)) or not low<=value<high if field=="longitude_deg" else isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(float(value)) or not low<=value<=high:
    errors.append(f"{body}: invalid {field}.")
 if "Rahu" in coordinates and "Ketu" in coordinates:
  try: separation=(float(coordinates["Ketu"]["longitude_deg"])-float(coordinates["Rahu"]["longitude_deg"]))%360
  except (KeyError,TypeError,ValueError): separation=None
  if separation is not None and abs(separation-180)>1e-6: errors.append("Ketu must be opposite Rahu by 180 degrees.")
 return {"valid":not errors,"errors":errors}
