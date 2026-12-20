"""Explicit tropical-to-sidereal longitude conversion and invariants."""
import math
def sidereal_longitude(tropical_longitude,ayanamsa_degrees):
 values=(tropical_longitude,ayanamsa_degrees)
 if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(float(v)) for v in values): raise ValueError("longitudes and ayanamsa must be finite numbers")
 return (float(tropical_longitude)-float(ayanamsa_degrees))%360.0
def sidereal_positions(tropical_positions,ayanamsa_degrees):
 if not isinstance(tropical_positions,dict) or not tropical_positions: raise ValueError("tropical_positions must be a non-empty mapping")
 return {name:sidereal_longitude(value,ayanamsa_degrees) for name,value in tropical_positions.items()}
