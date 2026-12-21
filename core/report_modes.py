"""Localized, scope-specific report sections for JyotiSangam."""


def _language(lang):
    return lang if lang in ("en", "bn", "hi") else "en"




_FIELD_LABELS = {
    "life_path": {"bn": "জীবনপথ সংখ্যা", "hi": "जीवन पथ अंक"},
    "birth_number": {"bn": "জন্ম সংখ্যা", "hi": "जन्मांक"},
    "moolank": {"bn": "মূলাঙ্ক", "hi": "मूलांक"},
    "bhagyank": {"bn": "ভাগ্যাঙ্ক", "hi": "भाग्यांक"},
    "personal_year": {"bn": "ব্যক্তিগত বছর", "hi": "व्यक्तिगत वर्ष"},
    "personal_month": {"bn": "ব্যক্তিগত মাস", "hi": "व्यक्तिगत माह"},
    "expression": {"bn": "অভিব্যক্তি সংখ্যা", "hi": "अभिव्यक्ति अंक"},
    "soul_urge": {"bn": "আত্মপ্রেরণা সংখ্যা", "hi": "आत्म-प्रेरणा अंक"},
    "personality": {"bn": "ব্যক্তিত্ব সংখ্যা", "hi": "व्यक्तित्व अंक"},
    "maturity": {"bn": "পরিপক্বতা সংখ্যা", "hi": "परिपक्वता अंक"},
    "pinnacles": {"bn": "শিখর চক্র", "hi": "शिखर चक्र"},
    "challenges": {"bn": "চ্যালেঞ্জ", "hi": "चुनौतियाँ"},
    "name_number": {"bn": "নাম সংখ্যা", "hi": "नाम अंक"},
    "method": {"bn": "পদ্ধতি", "hi": "पद्धति"},
    "hand_shape": {"bn": "হাতের আকৃতি", "hi": "हाथ का आकार"},
    "life_line": {"bn": "জীবনরেখা", "hi": "जीवन रेखा"},
    "head_line": {"bn": "মস্তিষ্করেখা", "hi": "मस्तिष्क रेखा"},
    "heart_line": {"bn": "হৃদয়রেখা", "hi": "हृदय रेखा"},
    "fate_line": {"bn": "ভাগ্যরেখা", "hi": "भाग्य रेखा"},
    "thumb": {"bn": "বুড়ো আঙুল", "hi": "अंगूठा"},
    "fingers": {"bn": "আঙুল", "hi": "उँगलियाँ"},
}
_METHOD_LABELS = {
    "Pythagorean": {"bn": "পাইথাগোরীয়", "hi": "पाइथागोरियन"},
    "Chaldean": {"bn": "ক্যালডীয়", "hi": "कैल्डियन"},
    "Indian Ank Jyotish": {"bn": "ভারতীয় অঙ্ক জ্যোতিষ", "hi": "भारतीय अंक ज्योतिष"},
}


def _display_label(value, lang):
    """Translate known report field/method labels; preserve unknown user data."""
    raw = str(value)
    if lang == "en":
        return raw.replace("_", " ").title()
    return (_FIELD_LABELS.get(raw, {}).get(lang)
            or _METHOD_LABELS.get(raw, {}).get(lang)
            or raw.replace("_", " ").title())


_PALM_TEXT = {
    "Indian Hasta Samudrika": {"bn": "ভারতীয় হস্তসামুদ্রিক", "hi": "भारतीय हस्त सामुद्रिक"},
    "Western Cheiromancy (Cheiro-influenced)": {"bn": "পাশ্চাত্য কাইরোম্যান্সি (চেইরো-প্রভাবিত)", "hi": "पाश्चात्य हस्तरेखा-विज्ञान (चीरो-प्रभावित)"},
    "Chinese Shou Xiang": {"bn": "চীনা শৌ শিয়াং", "hi": "चीनी शोउ शियांग"},
    "Benham-style descriptive analysis": {"bn": "বেনহাম-ধারার বর্ণনামূলক বিশ্লেষণ", "hi": "बेन्हम-शैली वर्णनात्मक विश्लेषण"},
    "Modern descriptive morphology": {"bn": "আধুনিক বর্ণনামূলক গঠনবিশ্লেষণ", "hi": "आधुनिक वर्णनात्मक आकृति-विवरण"},
    "traditional hand form, mounts and major-line descriptors": {"bn": "হাতের গঠন, পর্বত ও প্রধান রেখার ঐতিহ্যগত বর্ণনা", "hi": "हाथ के आकार, पर्वतों और प्रमुख रेखाओं का पारंपरिक वर्णन"},
    "major-line continuity, hand form and finger proportions": {"bn": "প্রধান রেখার ধারাবাহিকতা, হাতের গঠন ও আঙুলের অনুপাত", "hi": "प्रमुख रेखाओं की निरंतरता, हाथ का आकार और उँगलियों का अनुपात"},
    "hand morphology and traditional palm features": {"bn": "হাতের গঠন ও ঐতিহ্যগত হস্ততালুর বৈশিষ্ট্য", "hi": "हाथ की बनावट और पारंपरिक हस्तरेखा विशेषताएँ"},
    "line form, hand structure and observed detail": {"bn": "রেখার ধরন, হাতের গঠন ও পর্যবেক্ষিত বিবরণ", "hi": "रेखाओं का रूप, हाथ की संरचना और देखे गए विवरण"},
    "measured proportions and visible morphology": {"bn": "পরিমাপ করা অনুপাত ও দৃশ্যমান গঠন", "hi": "मापे गए अनुपात और दिखाई देने वाली बनावट"},
    "regional texts and line/mount correspondences vary; no single canonical rule table is asserted": {"bn": "আঞ্চলিক গ্রন্থে রেখা ও পর্বতের ব্যাখ্যা ভিন্ন; এখানে কোনো একক সর্বজনস্বীকৃত নিয়মতালিকা দাবি করা হয় না", "hi": "क्षेत्रीय ग्रंथों में रेखाओं और पर्वतों की व्याख्या भिन्न है; यहाँ किसी एक सर्वमान्य नियम-सूची का दावा नहीं है"},
    "historical authors differ; interpretive symbolism is not validated prediction": {"bn": "ঐতিহাসিক লেখকদের মতভেদ রয়েছে; প্রতীকী ব্যাখ্যা যাচাইকৃত ভবিষ্যদ্বাণী নয়", "hi": "ऐतिहासिक लेखकों के मत अलग हैं; प्रतीकात्मक व्याख्या प्रमाणित भविष्यवाणी नहीं है"},
    "schools and regional conventions differ; these labels are comparative prompts only": {"bn": "বিভিন্ন শাখা ও আঞ্চলিক রীতিতে পার্থক্য রয়েছে; এই নামগুলি কেবল তুলনামূলক আলোচনার সহায়ক", "hi": "विभिन्न शाखाओं और क्षेत्रीय परंपराओं में अंतर है; ये नाम केवल तुलनात्मक संकेत हैं"},
    "not a clinical or scientifically validated assessment": {"bn": "এটি চিকিৎসাগত বা বৈজ্ঞানিকভাবে যাচাইকৃত মূল্যায়ন নয়", "hi": "यह चिकित्सकीय या वैज्ञानिक रूप से प्रमाणित आकलन नहीं है"},
    "descriptive measurements only; no personality, health or fate inference": {"bn": "শুধু বর্ণনামূলক পরিমাপ; ব্যক্তিত্ব, স্বাস্থ্য বা ভাগ্য সম্পর্কে কোনো সিদ্ধান্ত নয়", "hi": "केवल वर्णनात्मक माप; व्यक्तित्व, स्वास्थ्य या भाग्य का कोई निष्कर्ष नहीं"},
}


def _localized_palm_text(value, lang):
    return _PALM_TEXT.get(str(value), {}).get(lang, value)


_PHOTO_STATUS = {
    "balanced": {"bn": "ভারসাম্যপূর্ণ", "hi": "संतुलित"},
    "too_dark": {"bn": "অতিরিক্ত অন্ধকার", "hi": "बहुत अँधेरा"},
    "too_bright": {"bn": "অতিরিক্ত উজ্জ্বল", "hi": "बहुत अधिक उज्ज्वल"},
    "usable": {"bn": "ব্যবহারযোগ্য", "hi": "उपयोग योग्य"},
    "soft_or_low_detail": {"bn": "অস্পষ্ট বা কম-বিস্তারিত", "hi": "धुंधला या कम विवरण"},
    "high": {"bn": "উচ্চ", "hi": "उच्च"},
    "moderate": {"bn": "মাঝারি", "hi": "मध्यम"},
    "low": {"bn": "কম", "hi": "कम"},
    "candidate crease-like regions only; no named palm-line recognition or fate inference": {
        "bn": "শুধু ভাঁজের মতো সম্ভাব্য অঞ্চল; নির্দিষ্ট হস্তরেখা শনাক্তকরণ বা ভাগ্য-অনুমান করা হয় না",
        "hi": "केवल संभावित रेखानुमा क्षेत्र; किसी नामित हस्तरेखा की पहचान या भाग्य का अनुमान नहीं",
    },
}


def _localized_photo_value(value, lang):
    return _PHOTO_STATUS.get(str(value), {}).get(lang, value)


def _localized_planet(value, lang):
    names = {
        "Sun": {"bn": "সূর্য", "hi": "सूर्य"},
        "Moon": {"bn": "চন্দ্র", "hi": "चन्द्र"},
        "Mars": {"bn": "মঙ্গল", "hi": "मंगल"},
        "Mercury": {"bn": "বুধ", "hi": "बुध"},
        "Jupiter": {"bn": "বৃহস্পতি", "hi": "बृहस्पति"},
        "Venus": {"bn": "শুক্র", "hi": "शुक्र"},
        "Saturn": {"bn": "শনি", "hi": "शनि"},
    }
    return names.get(str(value), {}).get(lang, value)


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
    lang = _language(lang)
    numerology = numerology if isinstance(numerology, dict) else {}
    palms = palms if isinstance(palms, dict) else {}
    remedies = remedies if isinstance(remedies, (list, tuple)) else []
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
            if not isinstance(values, dict):
                continue
            chosen = {k: v for k, v in values.items()
                      if k in ("life_path", "birth_number", "moolank", "bhagyank", "personal_year")}
            if chosen:
                lines.append("• " + _display_label(method, lang) + ": " + ", ".join(f"{_display_label(k, lang)}={v}" for k, v in chosen.items()))
    else:
        lines.append("• " + {"en":"Numerology values are unavailable.",
                             "bn":"সংখ্যাতত্ত্বের তথ্য উপলব্ধ নয়।",
                             "hi":"अंक ज्योतिष के मान उपलब्ध नहीं हैं।"}[lang])
    lines.extend(["", "[b]" + palm_title + "[/b]"])
    hand_labels = {"en":("Left hand","Right hand"),"bn":("বাম হাত","ডান হাত"),
                   "hi":("बायाँ हाथ","दायाँ हाथ")}[lang]
    for hand, label in zip(("left","right"), hand_labels):
        observed = [f"{_display_label(k, lang)}: {v}" for k, v in (palms or {}).get(hand, {}).items()
                    if v not in ("not_observed","unclear",None,"",[])]
        lines.append("• " + label + ": " + ("; ".join(observed) if observed else
                     {"en":"not observed","bn":"পর্যবেক্ষণ করা হয়নি","hi":"अवलोकन नहीं किया"}[lang]))
    lines.extend(["", "[b]" + remedy_title + "[/b]"])
    for item in (remedies or [])[:2]:
        mantra = item.get("mantra", ("", "", "", ""))
        lines.append("• " + _localized_planet(item.get("planet", "Traditional focus"), lang) + " — " + item.get("yantra", ""))
        if mantra:
            lines.append("  " + str(mantra[0]) + " / " + str(mantra[2]))
    lines.extend(["", note])
    return "\n".join(lines)


def build_numerology_report(numerology, lang="en"):
    lang = _language(lang)
    numerology = numerology if isinstance(numerology, dict) else {}
    headings = {"en":"DETAILED NUMEROLOGY REPORT","bn":"বিস্তারিত সংখ্যাতত্ত্ব প্রতিবেদন",
                "hi":"विस्तृत अंक ज्योतिष रिपोर्ट"}
    if not numerology:
        return headings[lang] + "\n\n" + {"en":"Numerology data is unavailable.",
            "bn":"সংখ্যাতত্ত্বের তথ্য উপলব্ধ নয়।","hi":"अंक ज्योतिष की जानकारी उपलब्ध नहीं है।"}[lang]
    lines = ["[b][color=F4D27A]" + headings[lang] + "[/color][/b]"]
    for method, values in numerology.items():
        lines.extend(["", "[b]" + _display_label(method, lang) + "[/b]"])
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
            lines.append("• " + _display_label(key, lang) + ": " + str(value))
    lines.extend(["", {"en":"Traditional numerology interpretation; not a scientific prediction.",
        "bn":"ঐতিহ্যগত সংখ্যাতত্ত্বের ব্যাখ্যা; বৈজ্ঞানিক ভবিষ্যদ্বাণী নয়।",
        "hi":"पारंपरिक अंक ज्योतिष व्याख्या; वैज्ञानिक भविष्यवाणी नहीं।"}[lang]])
    return "\n".join(lines)


def build_palmistry_report(palms, lang="en", photo_paths=None):
    """Build a descriptive bilateral report with explicit method/provenance limits."""
    lang = _language(lang)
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
                lines.append("• " + _display_label(key, lang) + ": " + str(value))
                count += 1
        if not count:
            lines.append("• " + {"en":"No clear observation entered.",
                "bn":"কোনো স্পষ্ট পর্যবেক্ষণ দেওয়া হয়নি।",
                "hi":"कोई स्पष्ट अवलोकन दर्ज नहीं है।"}[lang])
        if clean["morphology"]:
            morphology_label = {"en": "Measured morphology (user-entered; use consistent units): ",
                "bn": "পরিমাপ করা হাতের গঠন (ব্যবহারকারীর দেওয়া তথ্য; একই একক ব্যবহার করুন): ",
                "hi": "मापी गई हस्त-आकृति (उपयोगकर्ता द्वारा दर्ज; समान इकाइयों का उपयोग करें): "}[lang]
            lines.append(morphology_label +
                         "; ".join(_display_label(k, lang) + "=" + str(v) for k,v in clean["morphology"].items()))
        photo = photo_paths.get(hand)
        if photo:
            quality = analyze_palm_photo(photo)
            photo_label = {"en": "Photo quality: ", "bn": "ছবির গুণমান: ", "hi": "फोटो की गुणवत्ता: "}[lang]
            exposure = {"en": " exposure; ", "bn": " এক্সপোজার; ", "hi": " एक्सपोज़र; "}[lang]
            contrast = {"en": " contrast.", "bn": " কনট্রাস্ট।", "hi": " कॉन्ट्रास्ट।"}[lang]
            scope_label = {"en": "Image analysis scope: ", "bn": "ছবি বিশ্লেষণের সীমা: ", "hi": "छवि विश्लेषण का दायरा: "}[lang]
            lines.append(photo_label + str(_localized_photo_value(quality["exposure"], lang)) + exposure +
                         str(_localized_photo_value(quality["sharpness"], lang)) + "; " +
                         str(_localized_photo_value(quality["contrast"], lang)) + contrast)
            lines.append(scope_label + str(_localized_photo_value(quality["recognition_scope"], lang)) + ".")
    school_heading = {"en": "SCHOOL-SPECIFIC INTERPRETIVE LENSES",
        "bn": "পদ্ধতিভিত্তিক ব্যাখ্যার দৃষ্টিভঙ্গি", "hi": "पद्धति-विशिष्ट व्याख्यात्मक दृष्टिकोण"}[lang]
    lines.extend(["", "[b]" + school_heading + "[/b]"])
    for school, details in school_specific_lenses((palms or {}).get("left", {})).items():
        lines.append("• " + _localized_palm_text(school, lang) + ": " + _localized_palm_text(details["focus"], lang) + ". " + _localized_palm_text(details["limit"], lang) + ".")
    cautions = {
        "en": [
            "Fingerprint classification is a manually selected fingertip-ridge category. A palm photograph cannot reliably classify fingerprints; use a separate, clear fingertip image and confirm the pattern manually.",
            "Image processing checks photo quality and crease-like texture only. It does not automatically identify the life, head, heart or fate line.",
            "Palmistry is a cultural/reflective tradition, not a scientifically validated way to predict events or assess health, lifespan, character or criminality.",
        ],
        "bn": [
            "আঙুলের ছাপের শ্রেণিবিন্যাস ব্যবহারকারী-নির্বাচিত আঙুলের রেখার ধরন। হাতের তালুর ছবি দিয়ে নির্ভরযোগ্যভাবে আঙুলের ছাপ শ্রেণিবিন্যাস করা যায় না; আলাদা পরিষ্কার আঙুলের ছবি নিয়ে ধরনটি হাতে যাচাই করুন।",
            "ছবি প্রক্রিয়াকরণ কেবল ছবির গুণমান ও ভাঁজের মতো গঠন পরীক্ষা করে। এটি স্বয়ংক্রিয়ভাবে জীবনরেখা, মস্তিষ্করেখা, হৃদয়রেখা বা ভাগ্যরেখা শনাক্ত করে না।",
            "হস্তরেখা একটি সাংস্কৃতিক ও আত্মপর্যালোচনামূলক পরম্পরা; ঘটনা, স্বাস্থ্য, আয়ু, চরিত্র বা অপরাধপ্রবণতা নির্ধারণের বৈজ্ঞানিকভাবে যাচাইকৃত পদ্ধতি নয়।",
        ],
        "hi": [
            "अंगुली-छाप वर्गीकरण उँगली की धारियों की उपयोगकर्ता-द्वारा चुनी गई श्रेणी है। हथेली की तस्वीर से अंगुली-छाप का विश्वसनीय वर्गीकरण नहीं किया जा सकता; अलग स्पष्ट उँगली की तस्वीर लेकर पैटर्न की मैन्युअल पुष्टि करें।",
            "छवि प्रसंस्करण केवल फोटो की गुणवत्ता और रेखाओं जैसी बनावट जाँचता है। यह जीवन, मस्तिष्क, हृदय या भाग्य रेखा की स्वचालित पहचान नहीं करता।",
            "हस्तरेखा एक सांस्कृतिक और आत्मचिंतनपरक परंपरा है; घटनाओं, स्वास्थ्य, आयु, चरित्र या अपराध का आकलन करने की वैज्ञानिक रूप से प्रमाणित विधि नहीं।",
        ],
    }
    lines.extend([""] + cautions[lang])
    return "\n".join(lines)
