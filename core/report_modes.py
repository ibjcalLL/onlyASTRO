"""Localized, scope-specific report sections for JyotiSangam."""


def _language(lang):
    return lang if lang in ("en", "bn", "hi") else "en"


def _strength_rows(chart):
    """Keep finite numeric strength rows and provide safe display defaults."""
    import math
    if not isinstance(chart, dict):
        return []
    rows = chart.get("strength_rows", [])
    if not isinstance(rows, (list, tuple)):
        return []
    clean = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        score = row.get("score", 0)
        if isinstance(score, bool) or not isinstance(score, (int, float)) or not math.isfinite(score):
            continue
        clean.append({"score": score, "planet": str(row.get("planet") or "Unknown planet"),
                      "sign": str(row.get("sign") or "unknown sign"), "house": row.get("house", "unknown")})
    return clean


def build_astro_bullet(kind, row, lang):
    """Build one localized astrology bullet for any report scope."""
    row = row if isinstance(row, dict) else {}
    planet, sign, house = row.get("planet", "Unknown planet"), row.get("sign", "unknown sign"), row.get("house", "unknown")
    lang = _language(lang)
    signs = {
        "bn": ["মেষ","বৃষ","মিথুন","কর্কট","সিংহ","কন্যা","তুলা","বৃশ্চিক","ধনু","মকর","কুম্ভ","মীন"],
        "hi": ["मेष","वृषभ","मिथुन","कर्क","सिंह","कन्या","तुला","वृश्चिक","धनु","मकर","कुंभ","मीन"],
    }
    english_signs = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
    planet_names = {
        "bn": {"Sun":"সূর্য","Moon":"চন্দ্র","Mars":"মঙ্গল","Mercury":"বুধ","Jupiter":"বৃহস্পতি","Venus":"শুক্র","Saturn":"শনি"},
        "hi": {"Sun":"सूर्य","Moon":"चन्द्र","Mars":"मंगल","Mercury":"बुध","Jupiter":"बृहस्पति","Venus":"शुक्र","Saturn":"शनि"},
    }
    if lang == "en":
        if kind == "strong": return f"{planet} has a supportive placement in {sign} (house {house})."
        if kind == "weak": return f"{planet} may need conscious development in {sign} (house {house})."
        return f"{planet}-related themes in house {house} may call for care and patience."
    localized_sign = signs[lang][english_signs.index(sign)] if sign in english_signs else sign
    localized_planet = planet_names[lang].get(planet, planet)
    if lang == "bn":
        if kind == "strong": return f"ভাব {house}-এ {localized_sign} রাশিতে {localized_planet}-এর অবস্থান সহায়ক হতে পারে।"
        if kind == "weak": return f"ভাব {house}-এ {localized_sign} রাশিতে {localized_planet}-এর ক্ষেত্রে সচেতন প্রচেষ্টা প্রয়োজন হতে পারে।"
        return f"{localized_planet}-সম্পর্কিত বিষয়ে ভাব {house}-এর ক্ষেত্রগুলি—ধৈর্য ও যত্নের সঙ্গে সামলান।"
    if kind == "strong": return f"भाव {house} में {localized_sign} राशि का {localized_planet} सहायक स्थिति दर्शाता है।"
    if kind == "weak": return f"भाव {house} में {localized_sign} राशि के {localized_planet} से जुड़े विषयों पर सचेत प्रयास उपयोगी हो सकता है।"
    return f"{localized_planet} से जुड़े भाव {house} के विषयों में धैर्य और सावधानी रखें।"



def build_overall_prediction(chart, numerology, palms, remedies, lang="en"):
    labels = {
        "en": ("OVERALL LIFE OUTLOOK", "Supportive themes", "Areas for mindful effort",
               "Numerology highlights", "Palmistry observations", "Traditional remedies",
               "Reflective synthesis only; not a guaranteed event, diagnosis or probability."),
        "bn": ("সামগ্রিক জীবন-ইঙ্গিত", "সহায়ক দিক", "যে বিষয়ে সচেতন প্রচেষ্টা দরকার",
               "সংখ্যাতত্ত্বের মূল দিক", "হস্তরেখার পর্যবেক্ষণ", "ঐতিহ্যগত প্রতিকার",
               "এটি চিন্তামূলক সমন্বয়; নিশ্চিত ঘটনা, রোগনির্ণয় বা সম্ভাবনার হার নয়।"),
        "hi": ("समग्र जीवन दृष्टि", "सहायक पक्ष", "जहाँ सजग प्रयास उपयोगी हो सकता है",
               "अंक ज्योतिष के मुख्य संकेत", "हस्तरेखा अवलोकन", "पारंपरिक उपाय",
               "यह चिंतनपरक सार है; निश्चित घटना, निदान या संभावना नहीं।"),
    }
    lang = _language(lang)
    title, strong, growth, numbers, palm_title, remedy_title, note = labels[lang]
    positives = [row for row in _strength_rows(chart) if row["score"] >= 2][:2]
    challenges = [row for row in _strength_rows(chart) if row["score"] <= -1][:2]
    lines = ["[b][color=F4D27A]" + title + "[/color][/b]", "", "[b]" + strong + "[/b]"]
    lines.extend("• " + build_astro_bullet("strong", row, lang) for row in positives)
    if not positives:
        lines.append("• " + {"en":"Build strengths through consistent effort.",
                             "bn":"নিয়মিত প্রচেষ্টায় শক্তি গড়ে তুলুন।",
                             "hi":"निरंतर प्रयास से क्षमताएँ विकसित करें।"}[lang])
    lines.extend(["", "[b]" + growth + "[/b]"])
    lines.extend("• " + build_astro_bullet("weak", row, lang) for row in challenges)
    if not challenges:
        lines.append("• " + {"en":"No major challenge is flagged by this simplified model.",
                             "bn":"এই সরল মডেলে বড় কোনো চ্যালেঞ্জ চিহ্নিত হয়নি।",
                             "hi":"इस सरल मॉडल में कोई बड़ा चुनौती संकेत नहीं मिला।"}[lang])
    lines.extend(["", "[b]" + numbers + "[/b]"])
    if numerology:
        for method, values in numerology.items():
            chosen = {k: v for k, v in values.items()
                      if k in ("life_path", "birth_number", "moolank", "bhagyank", "personal_year")}
            if chosen:
                lines.append("• " + method + ": " + ", ".join(f"{k.replace('_',' ')}={v}" for k, v in chosen.items()))
    else:
        lines.append("• " + {"en":"Numerology values are unavailable.",
                             "bn":"সংখ্যাতত্ত্বের তথ্য উপলব্ধ নয়।",
                             "hi":"अंक ज्योतिष के मान उपलब्ध नहीं हैं।"}[lang])
    lines.extend(["", "[b]" + palm_title + "[/b]"])
    hand_labels = {"en":("Left hand","Right hand"),"bn":("বাম হাত","ডান হাত"),
                   "hi":("बायाँ हाथ","दायाँ हाथ")}[lang]
    for hand, label in zip(("left","right"), hand_labels):
        observed = [f"{k.replace('_',' ')}: {v}" for k, v in (palms or {}).get(hand, {}).items()
                    if v not in ("not_observed","unclear",None,"",[])]
        lines.append("• " + label + ": " + ("; ".join(observed) if observed else
                     {"en":"not observed","bn":"পর্যবেক্ষণ করা হয়নি","hi":"अवलोकन नहीं किया"}[lang]))
    lines.extend(["", "[b]" + remedy_title + "[/b]"])
    for item in (remedies or [])[:2]:
        mantra = item.get("mantra", ("", "", "", ""))
        lines.append("• " + item.get("planet", "Traditional focus") + " — " + item.get("yantra", ""))
        if mantra:
            lines.append("  " + str(mantra[0]) + " / " + str(mantra[2]))
    lines.extend(["", note])
    return "\n".join(lines)


def build_numerology_report(numerology, lang="en"):
    headings = {"en":"DETAILED NUMEROLOGY REPORT","bn":"বিস্তারিত সংখ্যাতত্ত্ব প্রতিবেদন",
                "hi":"विस्तृत अंक ज्योतिष रिपोर्ट"}
    if not numerology:
        return headings[lang] + "\n\n" + {"en":"Numerology data is unavailable.",
            "bn":"সংখ্যাতত্ত্বের তথ্য উপলব্ধ নয়।","hi":"अंक ज्योतिष की जानकारी उपलब्ध नहीं है।"}[lang]
    lines = ["[b][color=F4D27A]" + headings[lang] + "[/color][/b]"]
    for method, values in numerology.items():
        lines.extend(["", "[b]" + method + "[/b]"])
        if isinstance(values, list):
            lines.extend("• " + str(value) for value in values)
            continue
        if not isinstance(values, dict):
            lines.append("• " + str(values))
            continue
        for key, value in values.items():
            if key == "method":
                continue
            if isinstance(value, dict):
                value = ", ".join(f"{k}: {v}" for k, v in value.items())
            elif isinstance(value, list):
                value = ", ".join(map(str, value))
            lines.append("• " + key.replace("_", " ").title() + ": " + str(value))
    lines.extend(["", {"en":"Traditional numerology interpretation; not a scientific prediction.",
        "bn":"ঐতিহ্যগত সংখ্যাতত্ত্বের ব্যাখ্যা; বৈজ্ঞানিক ভবিষ্যদ্বাণী নয়।",
        "hi":"पारंपरिक अंक ज्योतिष व्याख्या; वैज्ञानिक भविष्यवाणी नहीं।"}[lang]])
    return "\n".join(lines)


def build_palmistry_report(palms, lang="en", photo_paths=None):
    """Build a descriptive bilateral report with explicit method/provenance limits."""
    headings = {"en":"DETAILED PALMISTRY REPORT","bn":"বিস্তারিত হস্তরেখা প্রতিবেদন",
                "hi":"विस्तृत हस्तरेखा रिपोर्ट"}
    labels = {"en":("Left hand","Right hand"),"bn":("বাম হাত","ডান হাত"),
              "hi":("बायाँ हाथ","दायाँ हाथ")}[lang]
    lines = ["[b][color=F4D27A]" + headings[lang] + "[/color][/b]"]
    photo_paths = photo_paths or {}
    from core.palmistry_engine import analyze_hand_observations, analyze_palm_photo, school_specific_lenses
    for hand, label in zip(("left","right"), labels):
        lines.extend(["", "[b]" + label + "[/b]"])
        observations = (palms or {}).get(hand, {})
        clean = analyze_hand_observations(observations)
        count = 0
        for key, value in observations.items():
            if value not in ("not_observed","not_assessed","unclear",None,"",[]):
                lines.append("• " + key.replace("_"," ").title() + ": " + str(value))
                count += 1
        if not count:
            lines.append("• " + {"en":"No clear observation entered.",
                "bn":"কোনো স্পষ্ট পর্যবেক্ষণ দেওয়া হয়নি।",
                "hi":"कोई स्पष्ट अवलोकन दर्ज नहीं है।"}[lang])
        if clean["morphology"]:
            lines.append("Measured morphology (user-entered; use consistent units): " +
                         "; ".join(k.replace("_"," ") + "=" + str(v) for k,v in clean["morphology"].items()))
        photo = photo_paths.get(hand)
        if photo:
            quality = analyze_palm_photo(photo)
            lines.append("Photo quality: " + quality["exposure"] + " exposure; " +
                         quality["sharpness"] + "; " + quality["contrast"] + " contrast.")
            lines.append("Image analysis scope: " + quality["recognition_scope"] + ".")
    lines.extend(["", "[b]SCHOOL-SPECIFIC INTERPRETIVE LENSES[/b]"])
    for school, details in school_specific_lenses((palms or {}).get("left", {})).items():
        lines.append("• " + school + ": " + details["focus"] + ". " + details["limit"] + ".")
    lines.extend(["", "Fingerprint classification is a manually selected fingertip-ridge category. " +
                  "A palm photograph cannot reliably classify fingerprints; use a separate, clear fingertip image and confirm the pattern manually.",
                  "Image processing checks photo quality and crease-like texture only. It does not automatically identify the life, head, heart or fate line.",
                  "Palmistry is a cultural/reflective tradition, not a scientifically validated way to predict events or assess health, lifespan, character or criminality."])
    return "\n".join(lines)
