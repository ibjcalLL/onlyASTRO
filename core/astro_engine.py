"""Educational multi-tradition astrology engine using Astronomy Engine positions."""
from math import cos, sin, tan, atan2, degrees, radians
from datetime import timezone, datetime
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
def planetary_longitudes(jd):
 """Return precision geocentric ecliptic longitudes from Astronomy Engine."""
 from core.precision_ephemeris import planetary_longitudes as precision_positions
 return precision_positions(jd)
def ayanamsa(jd):
    """Return mean Lahiri IENA ayanamsha in degrees.

    Formula 2 from the Indian Ephemeris and Nautical Almanac:
    A = 22°27′37.65″ + 5025.75″T + 1.11″T²,
    where T is Julian centuries of 36525 ephemeris days from JD 2415020.0
    (1900 January 0.5 ET). This is the mean polynomial: it does not add
    date-specific nutation and must not be confused with true Lahiri values.
    """
    import math
    if isinstance(jd, bool) or not isinstance(jd, (int, float)):
        raise TypeError("Julian day must be a real numeric value, not a boolean.")
    value = float(jd)
    if not math.isfinite(value):
        raise ValueError("Julian day must be finite.")
    if not 1_000_000.0 <= value <= 4_000_000.0:
        raise ValueError("Julian day is outside the supported astronomical range.")
    t = (value - 2415020.0) / 36525.0
    arcseconds = 22 * 3600 + 27 * 60 + 37.65 + 5025.75 * t + 1.11 * t * t
    return arcseconds / 3600.0

AYANAMSA_MODEL = "Lahiri IENA mean polynomial (nutation excluded)"
def ascendant(jd, lat, lon):
    """Calculate the tropical ascendant from UT1, longitude and geodetic latitude.

    Greenwich mean sidereal time uses the IAU 1982 expression (UTC is used as
    the UT1 approximation). Mean obliquity uses the IAU 2006 polynomial at TT.
    Inputs are finite numeric values; latitude is strictly inside the poles
    and longitude is constrained to the conventional -180..+180 degree range.
    """
    import math
    from core.precision_ephemeris import _validated_julian_day
    jd = _validated_julian_day(jd)
    for value, label in ((lat, "Latitude"), (lon, "Longitude")):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(label + " must be a real numeric value, not a boolean.")
        if not math.isfinite(float(value)):
            raise ValueError(label + " must be finite.")
    latitude = float(lat)
    longitude = float(lon)
    if not -90.0 < latitude < 90.0:
        raise ValueError("Latitude must be strictly between -90 and +90 degrees.")
    if not -180.0 <= longitude <= 180.0:
        raise ValueError("Longitude must be between -180 and +180 degrees.")

    t_ut = (jd - 2451545.0) / 36525.0
    gmst = (
        280.46061837
        + 360.98564736629 * (jd - 2451545.0)
        + 0.000387933 * t_ut * t_ut
        - (t_ut ** 3) / 38710000.0
    )
    lst = radians(norm(gmst + longitude))

    from core.precision_ephemeris import terrestrial_julian_day
    jd_tt = terrestrial_julian_day(jd)
    t_tt = (jd_tt - 2451545.0) / 36525.0
    eps_arcseconds = (
        84381.406
        - 46.836769 * t_tt
        - 0.0001831 * t_tt ** 2
        + 0.00200340 * t_tt ** 3
        - 5.76e-7 * t_tt ** 4
        - 4.34e-8 * t_tt ** 5
    )
    eps = radians(eps_arcseconds / 3600.0)
    phi = radians(latitude)
    return norm(degrees(atan2(
        -cos(lst),
        sin(eps) * tan(phi) + cos(eps) * sin(lst),
    )))
def sign(lon): return SIGNS[int(norm(lon)//30)]
def nak_info(lon):
 from core.dasha_engine import NAKSHATRA_SPAN, nakshatra_index
 span=NAKSHATRA_SPAN; value=norm(lon); idx=nakshatra_index(value); within=value-idx*span; pada=min(4,int(within/(span/4))+1)
 pos=within/span; total=0; sub=DASHAS[(idx + 8) % 9]
 start = idx % 9
 sequence = DASHAS[start:] + DASHAS[:start]
 for lord in sequence:
  total += YEARS[DASHAS.index(lord)] / 120
  if pos < total:
   sub = lord
   break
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
        elif planet in exalted and current == SIGNS[(SIGNS.index(exalted[planet]) + 6) % 12]:
            status = "in_fall"
        else:
            # Modern outer planets do not have universally agreed classical
            # domicile/exaltation/fall assignments in this table.
            status = "not_classically_assigned" if planet not in exalted else "peregrine_or_other"
        rows.append({"planet": planet, "sign": current, "dignity": status})
    return rows

def calculate_chart(birth_utc,latitude,longitude):
 from core.precision_ephemeris import planetary_ecliptic_coordinates
 from core.astronomy_engine_status import engine_runtime_info
 jd=julian_day(birth_utc)
 astronomy_positions=planetary_ecliptic_coordinates(jd)
 trop={body: coordinates["longitude_deg"]
       for body, coordinates in astronomy_positions.items()}
 astronomy_metadata=engine_runtime_info()
 asc_t=ascendant(jd,latitude,longitude); ay=ayanamsa(jd)
 sid={p:norm(v-ay) for p,v in trop.items()}; asc_s=norm(asc_t-ay); nk,pada,nlord,sub=nak_info(sid["Moon"])
 from core.dasha_engine import calculate_vimshottari_timeline
 dasha_timeline = calculate_vimshottari_timeline(
     sid["Moon"], birth_utc, datetime.now(timezone.utc)
 )
 dasha_index = dasha_timeline["nakshatra_index_1_based"] - 1
 dasha_balance = dasha_timeline["birth_balance_years"]
 dasha_sequence = [DASHAS[(dasha_index+i)%9] for i in range(9)]
 vargas = __import__("core.divisional_charts", fromlist=["calculate_divisional_charts"]).calculate_divisional_charts(sid)

 digits=[int(c) for c in birth_utc.strftime("%Y%m%d")]; life=sum(digits)
 while life>9 and life not in (11,22,33): life=sum(int(c) for c in str(life))
 bn=birth_utc.day
 while bn>9: bn=sum(int(c) for c in str(bn))
 from core.shadbala_engine import (calculate_naisargika_bala, calculate_uchcha_bala, calculate_dig_bala, calculate_kendra_bala, calculate_partial_sthana_bala)
 systems={
 "Vedic (Sidereal)":{"ascendant":sign(asc_s),"moon_sign":sign(sid["Moon"]),"nakshatra":nk,"pada":pada,"positions":sid,"strengths":_scores(sid,asc_s),"naisargika_bala":calculate_naisargika_bala(),"uchcha_bala":calculate_uchcha_bala({p: sid[p] for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")}),"dig_bala":calculate_dig_bala({p: sid[p] for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")}, asc_s),"kendra_bala":calculate_kendra_bala({p: sid[p] for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")}, asc_s),"partial_sthana_bala":calculate_partial_sthana_bala({p: sid[p] for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")}, asc_s)},
 "Western (Tropical)":{"ascendant":sign(asc_t),"sun_sign":sign(trop["Sun"]),"moon_sign":sign(trop["Moon"]),"positions":trop,"strengths":_scores(trop,asc_t)},
 "Jaimini-inspired":__import__("core.jaimini_engine", fromlist=["calculate_jaimini_layer"]).calculate_jaimini_layer(sid, asc_s),
 "Vimshottari Dasha":{"birth_mahadasha":nlord,"balance_years":round(dasha_balance,2),"sequence":dasha_sequence,"timeline":dasha_timeline,"note":"Date-based Vimshottari Mahadasha and Antardasha timeline; 365.2425-day dasha year convention is stated in the timeline."},
 "Numerology":{"life_path":life,"birth_number":bn},
 "Chinese Zodiac":{"animal":ANIMALS[(birth_utc.year-4)%12],"element":["Wood","Wood","Fire","Fire","Earth","Earth","Metal","Metal","Water","Water"][(birth_utc.year-4)%10]},
 "Vedic Navamsa (D9)":{"planetary_signs":vargas["charts"]["D9"],"method":"D9 placements from the shared divisional-chart engine."},
 "Western Planetary Aspects":{"aspects":_western_aspects(trop),"method":"Major conjunction, sextile, square, trine and opposition aspects with stated angular orbs."},
 "Parashari Graha Drishti":{"aspects":_vedic_graha_drishti(sid,asc_s),"method":"Sign-based 7th aspects plus traditional Mars, Jupiter and Saturn special aspects."},
 "Planetary Dignity":{"placements":_dignity_table(sid),"method":"Own-sign, exaltation and fall checks; other dignity conditions are not inferred."},
 "Annual Profection":{"age_years":max(0,__import__("datetime").date.today().year-birth_utc.year),"activated_house":(max(0,__import__("datetime").date.today().year-birth_utc.year)%12)+1,"method":"Simple annual profection house count by completed calendar-year age; exact birthday boundary needs local-date refinement."}}
 systems["KP-inspired"] = __import__("core.kp_engine", fromlist=["calculate_kp_layer"]).calculate_kp_layer(sid, asc_s, jd)
 systems["Vedic Divisional Charts"] = vargas
 systems["KP-inspired"]["second_sensitivity"] = __import__("core.kp_engine", fromlist=["compare_second_boundaries"]).compare_second_boundaries(sid, asc_s, jd, latitude, longitude)
 return {
     "julian_day": jd,
     "ayanamsa": round(ay, 6),
     "ayanamsa_model": AYANAMSA_MODEL,
     "ascendant": asc_s,
     "positions": sid,
     "systems": systems,
     "strength_rows": _scores(sid, asc_s),
     "astronomy": {
         "positions": astronomy_positions,
         "julian_day_utc": jd,
         "time_scale_note": (
             "UTC is used as the UT1 proxy; TT conversion applies the "
             "Astronomy Engine Delta-T model with DUT1 defaulting to zero."
         ),
         **astronomy_metadata,
     },
 }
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
 "Sun":("ॐ सूर्याय नमः","ওঁ সূর্যায় নমঃ","Om Suryaya Namah","ॐ सूर्याय नमः"),
 "Moon":("ॐ सोमाय नमः","ওঁ সোমায় নমঃ","Om Somaya Namah","ॐ सोमाय नमः"),
 "Mars":("ॐ भौमाय नमः","ওঁ ভৌমায় নমঃ","Om Bhaumaya Namah","ॐ भौमाय नमः"),
 "Mercury":("ॐ बुधाय नमः","ওঁ বুধায় নমঃ","Om Budhaya Namah","ॐ बुधाय नमः"),
 "Jupiter":("ॐ बृहस्पतये नमः","ওঁ বৃহস্পতয়ে নমঃ","Om Brihaspataye Namah","ॐ बृहस्पतये नमः"),
 "Venus":("ॐ शुक्राय नमः","ওঁ শুক্রায় নমঃ","Om Shukraya Namah","ॐ शुक्राय नमः"),
 "Saturn":("ॐ शनैश्चराय नमः","ওঁ শনৈশ্চরায় নমঃ","Om Shanaishcharaya Namah","ॐ शनैश्चराय नमः")}
YANTRAS={"Sun":"Surya Yantra: use a respectfully sourced image or plate as a focus for discipline and clarity.","Moon":"Chandra Yantra: use a traditional diagram as a focus for calm reflection and regular routines.","Mars":"Mangal Yantra: devotional focus for patience, courage and constructive action.","Mercury":"Budh Yantra: focus for learning, communication and thoughtful decisions.","Jupiter":"Guru Yantra: devotional reminder of study, generosity and wise counsel.","Venus":"Shukra Yantra: focus for harmony, creativity and respectful relationships.","Saturn":"Shani Yantra: reminder of responsibility, service, consistency and patience."}
def remedies(chart):
 """Recommend only planets with a defined traditional remedy entry.

 Modern outer planets can appear in the astronomy positions and strength
 rows, but they do not have entries in this app's classical Yantra/mantra
 catalogue. Exclude them rather than raising a KeyError or inventing a
 traditional remedy mapping.
 """
 rows = (chart or {}).get("strength_rows", [])
 eligible = [
     row for row in rows
     if row.get("planet") in MANTRAS and row.get("planet") in YANTRAS
 ]
 chosen = [row["planet"] for row in sorted(
     eligible, key=lambda row: (row.get("score", 0), row["planet"])
 )[:2]]
 return [
     {"planet": planet, "yantra": YANTRAS[planet], "mantra": MANTRAS[planet]}
     for planet in chosen
 ]
