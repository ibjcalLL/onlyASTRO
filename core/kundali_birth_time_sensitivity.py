"""Summarize ascendant and Moon-sign changes across supplied birth-time samples."""
def summarize_birth_time_samples(samples):
 if not isinstance(samples,(list,tuple)) or len(samples)<2: raise ValueError("At least two time samples are required.")
 asc=[]; moon=[]
 for index,item in enumerate(samples):
  if not isinstance(item,dict): raise ValueError(f"Sample {index} must be a mapping.")
  for key,target in (("ascendant",asc),("moon_longitude",moon)):
   value=item.get(key)
   if isinstance(value,bool) or not isinstance(value,(int,float)) or not 0<=value<360: raise ValueError(f"Sample {index} has invalid {key}.")
   target.append(float(value))
 def circular_delta(a,b): return abs((a-b+180)%360-180)
 asc_signs=[int(v//30) for v in asc]; moon_signs=[int(v//30) for v in moon]
 return {"sample_count":len(samples),"ascendant_signs":asc_signs,"moon_signs":moon_signs,
         "ascendant_sign_changed":len(set(asc_signs))>1,"moon_sign_changed":len(set(moon_signs))>1,
         "max_ascendant_delta_degrees":round(max(circular_delta(asc[0],v) for v in asc),8),
         "max_moon_delta_degrees":round(max(circular_delta(moon[0],v) for v in moon),8),
         "interpretation":"Birth-time sensitivity summary; not a statistical confidence estimate."}
