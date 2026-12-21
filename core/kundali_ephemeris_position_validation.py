"""Validate ephemeris longitude/latitude maps."""
import math
def validate_ephemeris_positions(positions, expected_bodies=None):
    if not isinstance(positions, dict) or not positions: raise ValueError("positions must be a non-empty mapping")
    if expected_bodies is not None and set(positions) != set(expected_bodies): raise ValueError("ephemeris body coverage mismatch")
    result={}
    for body,value in positions.items():
        lon,lat=(value.get("longitude"),value.get("latitude")) if isinstance(value,dict) else (value,0.0)
        if lon is None or lat is None: raise ValueError(f"{body} requires longitude and latitude")
        for x in (lon,lat):
            if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(float(x)): raise ValueError(f"{body} coordinates must be finite numbers")
        if not -90<=float(lat)<=90: raise ValueError(f"{body} latitude out of range")
        result[body]={"longitude":float(lon)%360,"latitude":float(lat)}
    return result
