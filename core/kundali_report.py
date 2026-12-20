"""Structured eight-part Kundali report built from the app's explicitly approximate chart."""
from datetime import date, timedelta
from math import floor

SIGNS = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
DASHA_LORDS = ["Ketu","Venus","Sun","Moon","Mars","Rahu","Jupiter","Saturn","Mercury"]
DASHA_YEARS = [7,20,6,10,7,18,16,19,17]
HOUSE_THEMES = [
    "identity, vitality and appearance", "resources, family and speech",
    "communication, skills and siblings", "home, roots and inner security",
    "learning, creativity, children and discernment", "work, service, health routines and challenges",
    "partnerships, marriage and agreements", "shared resources, change and research",
    "beliefs, higher learning and long journeys", "career, responsibility and public role",
    "community, networks and aspirations", "rest, retreat, expenses and release",
]
def _sign_index(longitude):
    return int(longitude % 360 // 30)
def _degree(longitude):
    return longitude % 30
def _node_longitude(jd, ayanamsa):
    # Mean ascending lunar node; approximate, not a true-node ephemeris.
    t = (jd - 2451545.0) / 36525.0
    tropical = (125.04452 - 1934.136261*t + 0.0020708*t*t + t*t*t/450000.0) % 360
    return (tropical - ayanamsa) % 360
def _fmt_position(name, longitude, asc_index):
    idx = _sign_index(longitude)
    house = (idx - asc_index) % 12 + 1
    return f"{name}: {SIGNS[idx]} { _degree(longitude):05.2f}° (House {house})"
def _dasha_periods(chart, birth_date):
    info = chart.get("systems", {}).get("Vimshottari Dasha", {})
    sequence = info.get("sequence", DASHA_LORDS)
    balance = max(0.0, float(info.get("balance_years", 0)))
    try:
        start = date.fromisoformat(birth_date)
    except (TypeError, ValueError):
        start = date.today()
    rows = []
    cursor = start
    first_years = balance
    for index, lord in enumerate(sequence):
        years = first_years if index == 0 else DASHA_YEARS[DASHA_LORDS.index(lord)]
        end = cursor + timedelta(days=round(years * 365.2425))
        rows.append(f"{lord}: {cursor.isoformat()} to {end.isoformat()} ({years:.2f} years)")
        if index == 0:
            sub_cursor = cursor
            total = DASHA_YEARS[DASHA_LORDS.index(lord)]
            sub_order = sequence[index:] + sequence[:index]
            for sub_lord in sub_order:
                sub_years = total * DASHA_YEARS[DASHA_LORDS.index(sub_lord)] / 120
                sub_end = sub_cursor + timedelta(days=round(sub_years * 365.2425))
                rows.append(f"  Antardasha {lord}/{sub_lord}: {sub_cursor.isoformat()} to {sub_end.isoformat()}")
                sub_cursor = sub_end
        cursor = end
    return rows
def _yogas(positions, asc):
    signs = {p: _sign_index(v) for p, v in positions.items()}
    found = []
    if "Jupiter" in signs and "Moon" in signs:
        separation = (signs["Jupiter"] - signs["Moon"]) % 12
        if separation in (0, 4, 8):
            found.append("Gaja-Kesari Yoga indication: Jupiter is in a kendra from the Moon by sign. Strength and cancellation conditions are not fully assessed.")
    if "Sun" in signs and "Mercury" in signs:
        delta = abs((positions["Sun"] - positions["Mercury"] + 180) % 360 - 180)
        if delta <= 14:
            found.append(f"Budha-Aditya Yoga indication: Sun and Mercury are within {delta:.1f}°; combustion and dignity need full assessment.")
    if "Mars" in signs and "Jupiter" in signs and signs["Mars"] == signs["Jupiter"]:
        found.append("Guru-Mangala Yoga indication: Mars and Jupiter share a sign.")
    return found or ["No listed major yoga was flagged by these limited rule checks. A full traditional yoga catalogue and cancellation analysis are not implemented."]
def build_kundali_report(chart, birth_date, language="en", selected_sections=None):
    """Build only the selected technical and life-area sections.

    Life-area content is a transparent house-based traditional overview, not a
    specialised predictive engine or a scientific assessment.
    """
    technical = (
        "rashi_d1", "navamsa_d9", "planetary_positions", "lagna",
        "nakshatra_pada", "vimshottari_dasha", "yogas", "bhava_analysis",
    )
    life_areas = (
        "life_personality", "life_forecast", "marriage_relationship", "career_job",
        "finance", "health_wellness", "dasha_periods", "dosha_remedies",
    )
    all_keys = technical + life_areas
    selected = set(all_keys if selected_sections is None else selected_sections)
    unknown = selected.difference(all_keys)
    if unknown:
        raise ValueError("Unknown Kundali section key(s): " + ", ".join(sorted(unknown)))
    if not selected:
        raise ValueError("Select at least one Kundali section.")

    positions = dict(chart.get("positions", {}))
    asc = float(chart.get("ascendant", 0))
    asc_index = _sign_index(asc)
    rahu = _node_longitude(float(chart.get("julian_day", 2451545.0)),
                           float(chart.get("ayanamsa", 0)))
    positions["Rahu"] = rahu
    positions["Ketu"] = (rahu + 180) % 360
    d9 = chart.get("systems", {}).get("Vedic Navamsa (D9)", {}).get("planetary_signs", {})
    nak = chart.get("systems", {}).get("Vedic (Sidereal)", {})
    names = {
      "en": ["RASHI CHART (D1)", "NAVAMSA CHART (D9)", "PLANETARY POSITIONS",
             "LAGNA / ASCENDANT", "NAKSHATRA & PADA", "VIMSHOTTARI DASHA",
             "IMPORTANT YOGA INDICATIONS", "BHAVA ANALYSIS — ALL 12 HOUSES"],
      "bn": ["রাশি কুণ্ডলী (D1)", "নবাংশ কুণ্ডলী (D9)", "গ্রহের অবস্থান",
             "লগ্ন", "নক্ষত্র ও পদ", "বিংশোত্তরী দশা",
             "গুরুত্বপূর্ণ যোগের ইঙ্গিত", "ভাব বিশ্লেষণ — ১২টি ভাব"],
      "hi": ["राशि कुंडली (D1)", "नवांश कुंडली (D9)", "ग्रहों की स्थिति",
             "लग्न", "नक्षत्र और पद", "विंशोत्तरी दशा",
             "महत्वपूर्ण योग संकेत", "भाव विश्लेषण — सभी 12 भाव"],
    }.get(language, ["RASHI CHART (D1)", "NAVAMSA CHART (D9)", "PLANETARY POSITIONS",
                     "LAGNA / ASCENDANT", "NAKSHATRA & PADA", "VIMSHOTTARI DASHA",
                     "IMPORTANT YOGA INDICATIONS", "BHAVA ANALYSIS — ALL 12 HOUSES"])
    lines = [
        "[b][color=F4D27A]JYOTISANGAM • KUNDALI[/color][/b]",
        "Birth date: " + str(birth_date),
        f"Sidereal ayanamsa used by current engine: {chart.get('ayanamsa', 'not available')}°",
        "Selected sections: " + str(len(selected)) + " of " + str(len(all_keys)),
        "Method note: approximate planetary model; verify precision-sensitive placements with a professional ephemeris.",
        "",
    ]

    if "rashi_d1" in selected:
        lines += [f"[b][color=F4D27A]1. {names[0]}[/color][/b]",
                  "Whole-sign house layout (house → sign → planets):"]
        for house in range(1, 13):
            sign_name = SIGNS[(asc_index + house - 1) % 12]
            occupants = [p for p, v in positions.items()
                         if (_sign_index(v) - asc_index) % 12 + 1 == house]
            lines.append(f"House {house}: {sign_name} — " +
                         (", ".join(occupants) if occupants else "no listed planet"))
        lines.append("")

    if "navamsa_d9" in selected:
        lines += [f"[b][color=F4D27A]2. {names[1]}[/color][/b]",
                  "D9 sign placements: " + "; ".join(f"{p}: {s}" for p, s in d9.items()),
                  "D9 is derived from the current approximate sidereal longitudes.", ""]

    if "planetary_positions" in selected:
        lines += [f"[b][color=F4D27A]3. {names[2]}[/color][/b]"]
        lines.extend(_fmt_position(p, v, asc_index) for p, v in positions.items())
        lines.append("")

    if "lagna" in selected:
        lines += [f"[b][color=F4D27A]4. {names[3]}[/color][/b]",
                  f"Lagna: {SIGNS[asc_index]} {_degree(asc):05.2f}° sidereal longitude.", ""]

    if "nakshatra_pada" in selected:
        lines += [f"[b][color=F4D27A]5. {names[4]}[/color][/b]",
                  f"Moon sign: {nak.get('moon_sign', 'not available')}",
                  f"Birth Nakshatra: {nak.get('nakshatra', 'not available')} • Pada {nak.get('pada', 'not available')}", ""]

    if "vimshottari_dasha" in selected:
        lines += [f"[b][color=F4D27A]6. {names[5]}[/color][/b]"]
        lines.extend(_dasha_periods(chart, birth_date))
        lines.append("")

    if "yogas" in selected:
        lines += [f"[b][color=F4D27A]7. {names[6]}[/color][/b]"]
        lines.extend("• " + yoga for yoga in _yogas(positions, asc))
        lines.append("")

    if "bhava_analysis" in selected:
        lines += [f"[b][color=F4D27A]8. {names[7]}[/color][/b]"]
        for house, theme in enumerate(HOUSE_THEMES, 1):
            sign_name = SIGNS[(asc_index + house - 1) % 12]
            occupants = [p for p, v in positions.items()
                         if (_sign_index(v) - asc_index) % 12 + 1 == house]
            lines.append(f"House {house} ({sign_name}): {theme}. " +
                         ("Occupants: " + ", ".join(occupants) + "."
                          if occupants else "No listed classical planet or node occupies this house."))
        lines.append("")

    area_specs = {
        "life_personality": ("LIFE & PERSONALITY PREDICTION", (1,),
                             "Identity, temperament, vitality and personal presentation."),
        "life_forecast": ("LIFE REPORT FORECAST", tuple(range(1, 13)),
                          "A broad overview of all twelve traditional life themes; not a dated event forecast."),
        "marriage_relationship": ("MARRIAGE & RELATIONSHIP REPORT", (7,),
                                 "Partnerships, marriage and agreements."),
        "career_job": ("CAREER / JOB PREDICTION", (10,),
                       "Career, responsibility and public role."),
        "finance": ("FINANCE PREDICTION", (2, 11),
                    "Resources, savings, income networks and aspirations."),
        "health_wellness": ("HEALTH, FITNESS & WELLNESS PREDICTION", (1, 6, 8),
                            "Traditional wellness-related house themes; not a medical assessment."),
        "dasha_periods": ("DASHA & IMPORTANT LIFE PERIODS PREDICTION", (),
                          "Timing is based on the approximate Vimshottari Dasha data shown above."),
        "dosha_remedies": ("DOSHA & REMEDIES", (6, 8, 12),
                           "Traditional challenge and remedy themes; no dosha diagnosis or guaranteed remedy is asserted."),
    }
    for key in life_areas:
        if key not in selected:
            continue
        heading, houses, description = area_specs[key]
        lines += [f"[b][color=F4D27A]{heading}[/color][/b]", description]
        if key == "dasha_periods":
            lines.extend(_dasha_periods(chart, birth_date))
        else:
            for house in houses:
                sign_name = SIGNS[(asc_index + house - 1) % 12]
                occupants = [p for p, v in positions.items()
                             if (_sign_index(v) - asc_index) % 12 + 1 == house]
                lines.append(
                    f"House {house} ({sign_name}): {HOUSE_THEMES[house - 1]}. "
                    + ("Listed occupants: " + ", ".join(occupants) + "."
                       if occupants else "No listed classical planet or node occupies this house.")
                )
        lines.append("")

    lines += [
        "Interpretations are traditional cultural guidance, not scientific findings or guaranteed outcomes.",
        "Calculation limitations: approximate ephemeris; mean Rahu/Ketu; whole-sign houses; limited yoga checks; Dasha dates are approximate. Antardasha sequence shown within the birth Mahadasha only.",
        "Life-area sections are concise house-based indicators, not specialised event-prediction modules.",
    ]
    return "\n".join(lines)
