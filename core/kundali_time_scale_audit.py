"""Numerical acceptance helpers for Julian-day time-scale conversions."""
import math
def assert_julian_day(value,name="Julian day"):
 if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or value<1_000_000: raise ValueError(f"{name} must be a finite astronomical Julian day")
 return float(value)
def validate_round_trip(original,restored,tolerance_seconds=2.0):
 a=assert_julian_day(original); b=assert_julian_day(restored)
 if isinstance(tolerance_seconds,bool) or not isinstance(tolerance_seconds,(int,float)) or not math.isfinite(tolerance_seconds) or tolerance_seconds<0: raise ValueError("tolerance_seconds must be non-negative and finite")
 error=abs(a-b)*86400
 return {"ok":error<=tolerance_seconds,"error_seconds":error,"tolerance_seconds":float(tolerance_seconds)}
