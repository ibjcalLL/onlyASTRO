"""Explicit coordinate-frame contract for Kundali payloads."""
import math
def validate_chart_coordinates(payload):
    if not isinstance(payload,dict): raise TypeError("payload must be a mapping")
    frame=payload.get("frame")
    if frame not in ("tropical","sidereal"): raise ValueError("frame must be tropical or sidereal")
    positions=payload.get("positions")
    if not isinstance(positions,dict) or not positions: raise ValueError("positions must be non-empty")
    out={}
    for name,value in positions.items():
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(float(value)): raise ValueError(f"invalid longitude for {name}")
        out[name]=float(value)%360
    ay=payload.get("ayanamsa_degrees")
    if frame=="sidereal" and (isinstance(ay,bool) or not isinstance(ay,(int,float)) or not math.isfinite(float(ay))): raise ValueError("sidereal frame requires finite ayanamsa")
    if frame=="tropical" and ay is not None: raise ValueError("tropical frame cannot declare ayanamsa")
    return {"frame":frame,"positions":out,"ayanamsa_degrees":None if ay is None else float(ay)}
