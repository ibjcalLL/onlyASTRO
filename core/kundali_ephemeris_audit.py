"""Validate geocentric ecliptic coordinate payloads and lunar node opposition."""
import math
REQUIRED=("Sun","Moon","Mercury","Venus","Mars","Jupiter","Saturn","Uranus","Neptune","Pluto","Rahu","Ketu")
def audit_ephemeris_coordinates(coordinates):
    errors=[]
    if not isinstance(coordinates,dict):
        return {"valid":False,"errors":["Coordinates must be a mapping."]}
    for body in REQUIRED:
        item=coordinates.get(body)
        if not isinstance(item,dict):
            errors.append(f"{body}: coordinate mapping missing.")
            continue
        longitude=item.get("longitude_deg")
        latitude=item.get("latitude_deg")
        if (isinstance(longitude,bool) or not isinstance(longitude,(int,float))
                or not math.isfinite(float(longitude)) or not 0 <= longitude < 360):
            errors.append(f"{body}: invalid longitude_deg.")
        if (isinstance(latitude,bool) or not isinstance(latitude,(int,float))
                or not math.isfinite(float(latitude)) or not -90 <= latitude <= 90):
            errors.append(f"{body}: invalid latitude_deg.")
    if "Rahu" in coordinates and "Ketu" in coordinates:
        try:
            separation=(float(coordinates["Ketu"]["longitude_deg"])-float(coordinates["Rahu"]["longitude_deg"]))%360
        except (KeyError,TypeError,ValueError):
            separation=None
        if separation is not None and abs(separation-180)>1e-6:
            errors.append("Ketu must be opposite Rahu by 180 degrees.")
    return {"valid":not errors,"errors":errors}
