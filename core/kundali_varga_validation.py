"""Validate divisional chart outputs against supported varga coverage."""
SUPPORTED_DIVISIONS=(1,2,3,4,7,9,10,12,16,20,24,27,30,40,45,60)
def validate_varga_result(result,required_divisions=SUPPORTED_DIVISIONS,required_planets=()):
 errors=[]
 charts=result.get("charts") if isinstance(result,dict) else None
 if not isinstance(charts,dict): return {"valid":False,"errors":["charts mapping is missing."]}
 for division in required_divisions:
  key=f"D{division}"; chart=charts.get(key)
  if not isinstance(chart,dict): errors.append(f"{key} chart is missing."); continue
  for planet in required_planets:
   if planet not in chart: errors.append(f"{key} missing {planet}.")
  for planet,sign in chart.items():
   if sign not in ("Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"): errors.append(f"{key} has invalid sign for {planet}.")
 return {"valid":not errors,"errors":errors}
