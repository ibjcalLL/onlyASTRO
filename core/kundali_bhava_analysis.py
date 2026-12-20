"""Deterministic whole-sign Bhava structure; descriptive, not predictive."""
SIGNS = ("Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces")
HOUSE_THEMES = (
"identity and vitality","resources and speech","communication and skills","home and roots",
"creativity and learning","service and routines","partnerships and agreements","shared resources and change",
"beliefs and higher learning","career and responsibility","networks and aspirations","rest and retreat")

def build_bhava_structure(ascendant, positions):
    if isinstance(ascendant, bool) or not isinstance(ascendant,(int,float)) or not 0 <= ascendant < 360:
        raise ValueError("Ascendant must be in [0, 360).")
    if not isinstance(positions,dict):
        raise ValueError("Planetary positions must be a mapping.")
    asc_sign=int(ascendant//30)
    houses=[]
    for number,theme in enumerate(HOUSE_THEMES,1):
        sign=SIGNS[(asc_sign+number-1)%12]
        occupants=[]
        for planet,longitude in positions.items():
            if isinstance(longitude,bool) or not isinstance(longitude,(int,float)) or not 0 <= longitude < 360:
                raise ValueError(f"Invalid longitude for {planet}.")
            if (int(longitude//30)-asc_sign)%12+1 == number:
                occupants.append(planet)
        houses.append({"house":number,"sign":sign,"theme":theme,"occupants":occupants})
    return {"system":"Whole-sign Bhava structure","houses":houses,
            "limitations":["No Bhava Chalit or Sripati cusps are applied.","House themes are traditional descriptions, not deterministic outcomes."]}
