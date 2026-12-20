"""Structural checks for D1 and D9 Kundali placement coverage."""
SIGNS = ("Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces")
PLANETS = ("Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn")

def audit_kundali_vargas(chart):
    errors = []
    if not isinstance(chart, dict):
        return {"valid": False, "errors": ["Chart must be a mapping."]}
    positions = chart.get("positions")
    if not isinstance(positions, dict) or any(p not in positions for p in PLANETS):
        errors.append("D1 must contain all seven classical planetary longitudes.")
    else:
        for p in PLANETS:
            value = positions[p]
            if isinstance(value, bool) or not isinstance(value, (int,float)) or not 0 <= value < 360:
                errors.append(f"D1 {p} longitude must be in [0, 360).")
    systems = chart.get("systems") if isinstance(chart.get("systems"), dict) else {}
    d9 = systems.get("Vedic Navamsa (D9)")
    signs = d9.get("planetary_signs") if isinstance(d9, dict) else None
    if not isinstance(signs, dict):
        errors.append("D9 planetary_signs mapping is missing.")
    else:
        for p in PLANETS:
            if signs.get(p) not in SIGNS:
                errors.append(f"D9 {p} sign is missing or invalid.")
    return {"valid": not errors, "errors": errors, "d1_planets": len(positions) if isinstance(positions,dict) else 0,
            "d9_planets": len(signs) if isinstance(signs,dict) else 0}
