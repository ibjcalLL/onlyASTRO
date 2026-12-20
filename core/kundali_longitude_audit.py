"""Boundary-safe zodiac longitude normalization and sign indexing."""
import math
def normalize_longitude(value):
 if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value): raise ValueError("longitude must be finite")
 return float(value)%360.0
def zodiac_sign_index(value): return int(normalize_longitude(value)//30.0)
def zodiac_degree(value): return normalize_longitude(value)%30.0
