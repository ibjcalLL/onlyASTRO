"""Educational multi-tradition astrology engine; approximate planetary positions only."""
from math import sin,cos,tan,atan2,sqrt
from datetime import timezone
SIGNS=["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
NAK=["Ashwini","Bharani","Krittika","Rohini","Mrigashira","Ardra","Punarvasu","Pushya","Ashlesha","Magha","Purva Phalguni","Uttara Phalguni","Hasta","Chitra","Swati","Vishakha","Anuradha","Jyeshtha","Mula","Purva Ashadha","Uttara Ashadha","Shravana","Dhanishta","Shatabhisha","Purva Bhadrapada","Uttara Bhadrapada","Revati"]
DASHAS=["Ketu","Venus","Sun","Moon","Mars","Rahu","Jupiter","Saturn","Mercury"]
YEARS=[7,20,6,10,7,18,16,19,17]
ANIMALS=["Rat","Ox","Tiger","Rabbit","Dragon","Snake","Horse","Goat","Monkey","Rooster","Dog","Pig"]
def norm(x): return x%360
def julian_day(dt):
 if dt.tzinfo is None: dt=dt.replace(tzinfo=timezone.utc)
 dt=dt.astimezone(timezone.utc); y,m=dt.year,dt.month
 day=dt.day+(dt.hour+(dt.minute+dt.second/60)/60)/24
 if m<=2: y-=1; m+=12
 a=y//100
 return int(365.25*(y+4716))+int(30.6001*(m+1))+day+2-a+a//4-1524.5
def _kepler(m,e):
 E=m+e*sin(m)*(1+e*cos(m))
 for _ in range(7): E-=(E-e*sin(E)-m)/(1-e*cos(E))
 return E
def _helio(jd,p):
 d=jd-2451543.5
 el={
 "Earth":(0,0,282.9404+4.70935e-5*d,1,.016709-1.151e-9*d,356.0470+.9856002585*d),
 "Mercury":(48.3313+3.24587e-5*d,7.0047+5e-8*d,29.1241+1.01444e-5*d,.387098,.205635+5.59e-10*d,168.6562+4.0923344368*d),
 "Venus":(76.6799+2.46590e-5*d,3.3946+2.75e-8*d,54.8910+1.38374e-5*d,.723330,.006773-1.302e-9*d,48.0052+1.6021302244*d),
 "Mars":(49.5574+2.11081e-5*d,1.8497-1.78e-8*d,286.5016+2.92961e-5*d,1.523688,.093405+2.516e-9*d,18.6021+.5240207766*d),
 "Jupiter":(100.4542+2.76854e-5*d,1.3030-1.557e-7*d,273.8777+1.64505e-5*d,5.20256,.048498+4.469e-9*d,19.8950+.0830853001*d),
 "Saturn":(113.6634+2.38980e-5*d,2.4886-1.081e-7*d,339.3939+2.97661e-5*d,9.55475,.055546-9.499e-9*d,316.9670+.0334442282*d)}
 N,i,w,a,e,M=el[p]; N,i,w,M=map(lambda x:x*3.141592653589793/180,(N,i,w,M%360))
 E=_kepler(M,e); xv=a*(cos(E)-e); yv=a*sqrt(1-e*e)*sin(E); v=atan2(yv,xv); r=sqrt(xv*xv+yv*yv)
 return (r*(cos(N)*cos(v+w)-sin(N)*sin(v+w)*cos(i)),r*(sin(N)*cos(v+w)+cos(N)*sin(v+w)*cos(i)),r*sin(v+w)*sin(i))
def _moon(jd):
 d=jd-2451543.5; N=125.1228-.0529538083*d; i=5.1454; w=318.0634+.1643573223*d
 a,e,M=60.2666,.054900,115.3654+13.0649929509*d
 N,i,w,M=map(lambda x:x*3.141592653589793/180,(N,i,w,M%360))
 E=_kepler(M,e); xv=a*(cos(E)-e); yv=a*sqrt(1-e*e)*sin(E); v=atan2(yv,xv)
 x=cos(N)*cos(v+w)-sin(N)*sin(v+w)*cos(i); y=sin(N)*cos(v+w)+cos(N)*sin(v+w)*cos(i)
 lon=norm(__import__("math").degrees(atan2(y,x)))
 Lm=norm(M*180/3.141592653589793+(w+N)*180/3.141592653589793)
 Ms=norm(356.0470+.9856002585*d); D=norm(Lm-(280.460+.9856474*d)); F=norm(Lm-N*180/3.141592653589793)
 import math
 lon+=-1.274*math.sin(math.radians(M*180/math.pi-2*D))+.658*math.sin(math.radians(2*D))-.186*math.sin(math.radians(Ms))
 lon+=-.059*math.sin(math.radians(2*M*180/math.pi-2*D))-.057*math.sin(math.radians(M*180/math.pi-2*D+Ms))+.053*math.sin(math.radians(M*180/math.pi+2*D))
 return norm(lon)
def planetary_longitudes(jd):
 earth=_helio(jd,"Earth"); import math
 out={"Sun":norm(math.degrees(atan2(-earth[1],-earth[0]))),"Moon":_moon(jd)}
 for p in ("Mercury","Venus","Mars","Jupiter","Saturn"):
  q=_helio(jd,p); out[p]=norm(math.degrees(atan2(q[1]-earth[1],q[0]-earth[0])))
 return out
def ayanamsa(jd): return 23.85675+(jd-2451545)*.0000383
def ascendant(jd,lat,lon):
 T=(jd-2451545)/36525; gmst=280.46061837+360.98564736629*(jd-2451545)+.000387933*T*T
 lst=__import__("math").radians(norm(gmst+lon)); eps=__import__("math").radians(23.4393-.013*T)
 phi=__import__("math").radians(max(-66,min(66,lat)))
 return norm(__import__("math").degrees(atan2(-cos(lst),sin(eps)*tan(phi)+cos(eps)*sin(lst))))
def sign(lon): return SIGNS[int(norm(lon)//30)]
def nak_info(lon):
 span=360/27; idx=int(norm(lon)//span); within=norm(lon)-idx*span; pada=int(within/(span/4))+1
 pos=within/span; total=0; sub=DASHAS[-1]
 for lord,yrs in zip(DASHAS,YEARS):
  total+=yrs/120
  if pos<=total: sub=lord; break
 return NAK[idx],pada,DASHAS[idx%9],sub
def _house(lon,asc): return (int(norm(lon)//30)-int(norm(asc)//30))%12+1
def _scores(pos,asc):
 own={"Mars":["Aries","Scorpio"],"Venus":["Taurus","Libra"],"Mercury":["Gemini","Virgo"],"Moon":["Cancer"],"Sun":["Leo"],"Jupiter":["Sagittarius","Pisces"],"Saturn":["Capricorn","Aquarius"]}
 exalt={"Sun":"Aries","Moon":"Taurus","Mars":"Capricorn","Mercury":"Virgo","Jupiter":"Cancer","Venus":"Pisces","Saturn":"Libra"}
 rows=[]
 for p,v in pos.items():
  s=sign(v); h=_house(v,asc); score=(2 if s in own.get(p,[]) else 0)+(2 if s==exalt.get(p) else 0)+(1 if h in (1,4,5,7,9,10,11) else -1 if h in (6,8,12) else 0)
  rows.append({"planet":p,"sign":s,"house":h,"score":score})
 return rows

def _navamsa_sign(longitude):
    """Calculate D9 sign from each 3°20′ navamsa segment."""
    sign_index = int(norm(longitude) // 30)
    segment = int((norm(longitude) % 30) / (30 / 9))
    # Movable, fixed and dual signs begin D9 sequences from different signs.
    start = sign_index if sign_index % 3 == 0 else (sign_index + 8) % 12 if sign_index % 3 == 1 else (sign_index + 4) % 12
    return SIGNS[(start + segment) % 12]

def _western_aspects(positions):
    """Major Ptolemaic aspects with explicit angular orbs."""
    aspects = ((0, "conjunction", 8), (60, "sextile", 4),
               (90, "square", 6), (120, "trine", 6), (180, "opposition", 8))
    planets = list(positions)
    found = []
    for i, first in enumerate(planets):
        for second in planets[i + 1:]:
            delta = abs(norm(positions[first] - positions[second]))
            separation = min(delta, 360 - delta)
            for angle, name, orb_limit in aspects:
                orb = abs(separation - angle)
                if orb <= orb_limit:
                    found.append({"planet_a": first, "planet_b": second,
                                  "aspect": name, "orb": round(orb, 2)})
                    break
    return found

def _vedic_graha_drishti(positions, ascendant_longitude):
    """Parashari sign-based planetary aspects, excluding nodes not calculated here."""
    special = {"Mars": (4, 7, 8), "Jupiter": (5, 7, 9),
               "Saturn": (3, 7, 10)}
    asc_sign = int(norm(ascendant_longitude) // 30)
    results = []
    for planet, longitude in positions.items():
        source_sign = int(norm(longitude) // 30)
        source_house = (source_sign - asc_sign) % 12 + 1
        for target_house in special.get(planet, (7,)):
            target_sign = SIGNS[(source_sign + target_house - 1) % 12]
            results.append({"planet": planet, "from_house": source_house,
                            "aspect_house": (source_house + target_house - 2) % 12 + 1,
                            "target_sign": target_sign,
                            "traditional_offset": target_house})
    return results

def _dignity_table(positions):
    own = {"Mars": ("Aries", "Scorpio"), "Venus": ("Taurus", "Libra"),
           "Mercury": ("Gemini", "Virgo"), "Moon": ("Cancer",),
           "Sun": ("Leo",), "Jupiter": ("Sagittarius", "Pisces"),
           "Saturn": ("Capricorn", "Aquarius")}
    exalted = {"Sun": "Aries", "Moon": "Taurus", "Mars": "Capricorn",
               "Mercury": "Virgo", "Jupiter": "Cancer", "Venus": "Pisces",
               "Saturn": "Libra"}
    rows = []
    for planet, longitude in positions.items():
        current = sign(longitude)
        if current in own.get(planet, ()):
            status = "domicile"
        elif current == exalted.get(planet):
            status = "exalted"
        elif current == SIGNS[(SIGNS.index(exalted[planet]) + 6) % 12]:
            status = "in_fall"
        else:
            status = "peregrine_or_other"
        rows.append({"planet": planet, "sign": current, "dignity": status})
    return rows

def calculate_chart(birth_utc,latitude,longitude):
 jd=julian_day(birth_utc); trop=planetary_longitudes(jd); asc_t=ascendant(jd,latitude,longitude); ay=ayanamsa(jd)
 sid={p:norm(v-ay) for p,v in trop.items()}; asc_s=norm(asc_t-ay); nk,pada,nlord,sub=nak_info(sid["Moon"])
 nak_span=360/27; nak_index=int(sid["Moon"]//nak_span); nak_fraction=(sid["Moon"]%nak_span)/nak_span
 dasha_index=nak_index%9; dasha_balance=YEARS[dasha_index]*(1-nak_fraction)
 dasha_sequence=[DASHAS[(dasha_index+i)%9] for i in range(9)]

 roles=["Atmakaraka","Amatyakaraka","Bhratrikaraka","Matrikaraka","Putrakaraka","Gnatikaraka","Darakaraka"]
 ordered=sorted(((p,norm(v)%30) for p,v in sid.items()),key=lambda z:z[1],reverse=True)
 digits=[int(c) for c in birth_utc.strftime("%Y%m%d")]; life=sum(digits)
 while life>9 and life not in (11,22,33): life=sum(int(c) for c in str(life))
 bn=birth_utc.day
 while bn>9: bn=sum(int(c) for c in str(bn))
 systems={
 "Vedic (Sidereal)":{"ascendant":sign(asc_s),"moon_sign":sign(sid["Moon"]),"nakshatra":nk,"pada":pada,"positions":sid,"strengths":_scores(sid,asc_s)},
 "Western (Tropical)":{"ascendant":sign(asc_t),"sun_sign":sign(trop["Sun"]),"moon_sign":sign(trop["Moon"]),"positions":trop,"strengths":_scores(trop,asc_t)},
 "KP-inspired":{"nakshatra":nk,"nakshatra_lord":nlord,"sub_lord":sub,"moon_sign":sign(sid["Moon"]),"note":"Simplified star/sub-lord layer; not a complete KP cusp chart."},
 "Jaimini-inspired":{"chara_karakas":[{"role":r,"planet":p,"degree":round(deg,2)} for r,(p,deg) in zip(roles,ordered)],"note":"Seven-karaka ranking approximation; full Jaimini techniques are not included."},
 "Vimshottari Dasha":{"birth_mahadasha":nlord,"balance_years":round(dasha_balance,2),"sequence":dasha_sequence,"note":"Birth-starting Mahadasha balance derived from Moon Nakshatra; later dates need a complete period calculator."},
 "Numerology":{"life_path":life,"birth_number":bn},
 "Chinese Zodiac":{"animal":ANIMALS[(birth_utc.year-4)%12],"element":["Wood","Wood","Fire","Fire","Earth","Earth","Metal","Metal","Water","Water"][(birth_utc.year-4)%10]},
 "Vedic Navamsa (D9)":{"planetary_signs":{p:_navamsa_sign(v) for p,v in sid.items()},"method":"Nine-part sign division; derived from the app's approximate sidereal longitudes."},
 "Western Planetary Aspects":{"aspects":_western_aspects(trop),"method":"Major conjunction, sextile, square, trine and opposition aspects with stated angular orbs."},
 "Parashari Graha Drishti":{"aspects":_vedic_graha_drishti(sid,asc_s),"method":"Sign-based 7th aspects plus traditional Mars, Jupiter and Saturn special aspects."},
 "Planetary Dignity":{"placements":_dignity_table(sid),"method":"Own-sign, exaltation and fall checks; other dignity conditions are not inferred."},
 "Annual Profection":{"age_years":max(0,__import__("datetime").date.today().year-birth_utc.year),"activated_house":(max(0,__import__("datetime").date.today().year-birth_utc.year)%12)+1,"method":"Simple annual profection house count by completed calendar-year age; exact birthday boundary needs local-date refinement."}}
 systems["KP-inspired"] = __import__("core.kp_engine", fromlist=["calculate_kp_layer"]).calculate_kp_layer(sid, asc_s, jd)
 systems["KP-inspired"]["second_sensitivity"] = __import__("core.kp_engine", fromlist=["compare_second_boundaries"]).compare_second_boundaries(sid, asc_s, jd, latitude, longitude)
 return {"julian_day":jd,"ayanamsa":round(ay,4),"ascendant":asc_s,"positions":sid,"systems":systems,"strength_rows":_scores(sid,asc_s)}
def synthesize(chart):
 rows=chart["strength_rows"]; pos=[r for r in rows if r["score"]>=2]; neg=[r for r in rows if r["score"]<=-1]
 strong=[f'{r["planet"]} has a supportive placement in {r["sign"]} (house {r["house"]}).' for r in pos[:4]] or ["The chart shows mixed placements; strengths may emerge through consistent effort and context."]
 weak=[f'{r["planet"]} may need conscious development in {r["sign"]} (house {r["house"]}).' for r in neg[:4]] or ["No strongly challenging placement is flagged by this simplified scoring model."]
 problems=[]
 for r in neg[:3]:
  topic={6:"routines, service and manageable competition",8:"change, uncertainty and shared resources",12:"rest, expenses and boundaries"}.get(r["house"],"patience and sustained effort")
  problems.append(f'{r["planet"]}-related themes may call for care around {topic}.')
 if not problems: problems=["No dominant challenge is flagged by this simplified model; consider real-life context and current transits."]
 agreement=(1 if sign(chart["positions"]["Moon"]) in ("Cancer","Taurus","Pisces") else 0)+(1 if chart["systems"]["Western (Tropical)"]["sun_sign"] in ("Leo","Aries","Sagittarius") else 0)+(1 if chart["systems"]["Numerology"]["life_path"] in (1,3,5,6,9) else 0)
 return {"strong":strong,"weak":weak,"problems":problems,"concordance":agreement,"concordance_label":["Low cross-system agreement","Some cross-system agreement","Moderate cross-system agreement","Several systems echo similar themes"][agreement]}
MANTRAS={
 "Sun":("ॐ सूर्याय नमः","ওঁ সূর্যায় নমঃ","Om Suryaya Namah","सूर्य देव को नमस्कार।"),
 "Moon":("ॐ सोमाय नमः","ওঁ সোমায় নমঃ","Om Somaya Namah","चन्द्र देव को नमस्कार।"),
 "Mars":("ॐ भौमाय नमः","ওঁ ভৌমায় নমঃ","Om Bhaumaya Namah","मंगल देव को नमस्कार।"),
 "Mercury":("ॐ बुधाय नमः","ওঁ বুধায় নমঃ","Om Budhaya Namah","बुध देव को नमस्कार।"),
 "Jupiter":("ॐ बृहस्पतये नमः","ওঁ বৃহস্পতয়ে নমঃ","Om Brihaspataye Namah","बृहস্পতি देव को नमस्कार।"),
 "Venus":("ॐ शुक्राय नमः","ওঁ শুক্রায় নমঃ","Om Shukraya Namah","शुक्र देव को नमस्कार।"),
 "Saturn":("ॐ शनैश्चराय नमः","ওঁ শনৈশ্চরায় নমঃ","Om Shanaishcharaya Namah","शनि देव को नमस्कार।")}
YANTRAS={"Sun":"Surya Yantra: use a respectfully sourced image or plate as a focus for discipline and clarity.","Moon":"Chandra Yantra: use a traditional diagram as a focus for calm reflection and regular routines.","Mars":"Mangal Yantra: devotional focus for patience, courage and constructive action.","Mercury":"Budh Yantra: focus for learning, communication and thoughtful decisions.","Jupiter":"Guru Yantra: devotional reminder of study, generosity and wise counsel.","Venus":"Shukra Yantra: focus for harmony, creativity and respectful relationships.","Saturn":"Shani Yantra: reminder of responsibility, service, consistency and patience."}
def remedies(chart):
 chosen=[r["planet"] for r in sorted(chart["strength_rows"],key=lambda x:x["score"])[:2]]
 return [{"planet":p,"yantra":YANTRAS[p],"mantra":MANTRAS[p]} for p in chosen]
