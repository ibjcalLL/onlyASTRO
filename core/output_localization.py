"""Final output localization for report-only language selection.

Input labels, text fields, and manual observation controls intentionally remain English.
This module translates common English labels and explanatory phrases emitted by
legacy calculation/report builders, without changing the underlying calculated values.
"""

from core.unicode_text import normalize_unicode

_TRANSLATIONS = {
    "bn": {
        "Supportive in this simplified natal model.": "এই সরলীকৃত জন্মছক মডেলে সহায়ক।",
        "requires deliberate attention.": "এ বিষয়ে সচেতন মনোযোগ প্রয়োজন।",
        "Strengths develop through consistent effort; no standout placement is flagged.": "নিয়মিত প্রচেষ্টায় শক্তি বিকশিত হয়; উল্লেখযোগ্য সহায়ক অবস্থান চিহ্নিত হয়নি।",
        "No major weakness is flagged by this simplified model.": "এই সরলীকৃত মডেলে বড় কোনো দুর্বলতা চিহ্নিত হয়নি।",
        "No major challenge is flagged by this simplified model.": "এই সরলীকৃত মডেলে বড় কোনো চ্যালেঞ্জ চিহ্নিত হয়নি।",
        "Avoid overcommitment; review practical constraints before major decisions.": "অতিরিক্ত দায়িত্ব নেবেন না; বড় সিদ্ধান্তের আগে বাস্তব সীমাবদ্ধতা পর্যালোচনা করুন।",
        "Birth numerology: life path ": "জন্মসংখ্যাতত্ত্ব: জীবনপথ সংখ্যা ",
        "; personal-year cycle shown below.": "; ব্যক্তিগত বছরের চক্র নিচে দেখানো হয়েছে।",
        "Birth numerology input unavailable; numerology cycle omitted.": "জন্মসংখ্যাতত্ত্বের তথ্য নেই; সংখ্যাতত্ত্বের চক্র বাদ দেওয়া হয়েছে।",
        "supportive in this simplified model.": "এই সরলীকৃত মডেলে সহায়ক।",
        "may merit reflection; not a prediction.": "বিবেচনার বিষয় হতে পারে; এটি ভবিষ্যদ্বাণী নয়।",
        "routines, service and manageable challenges": "দৈনন্দিন রুটিন, সেবা ও সামলানো যায় এমন চ্যালেঞ্জ",
        "change, uncertainty and shared resources": "পরিবর্তন, অনিশ্চয়তা ও যৌথ সম্পদ",
        "rest, expenses and personal boundaries": "বিশ্রাম, ব্যয় ও ব্যক্তিগত সীমারেখা",
        "traditional symbolism only": "শুধুমাত্র ঐতিহ্যগত প্রতীকী ব্যাখ্যা",
        "Left hand": "বাম হাত", "Right hand": "ডান হাত",
        "not observed": "পর্যবেক্ষণ করা হয়নি",
        "Hand shape": "হাতের আকৃতি", "Life line": "জীবনরেখা", "Head line": "মস্তিষ্করেখা",
        "Heart line": "হৃদয়রেখা", "Fate line": "ভাগ্যরেখা", "Thumb": "বুড়ো আঙুল",
        "Fingers": "আঙুল",
        "Hand_shape": "হাতের আকৃতি", "Life_line": "জীবনরেখা", "Head_line": "মস্তিষ্করেখা",
        "Heart_line": "হৃদয়রেখা", "Fate_line": "ভাগ্যরেখা",
        "Detailed Numerology Report": "বিস্তারিত সংখ্যাতত্ত্ব প্রতিবেদন",
        "Detailed Palmistry Report": "বিস্তারিত হস্তরেখা প্রতিবেদন",
        "Pythagorean": "পাইথাগোরীয়", "Chaldean": "ক্যালডীয়",
        "Indian Ank Jyotish": "ভারতীয় অঙ্ক জ্যোতিষ",
        "life path": "জীবনপথ সংখ্যা", "birth number": "জন্ম সংখ্যা",
        "personal year": "ব্যক্তিগত বছর", "personal month": "ব্যক্তিগত মাস",
        "expression": "অভিব্যক্তি সংখ্যা", "soul urge": "আত্মপ্রেরণা সংখ্যা",
        "personality": "ব্যক্তিত্ব সংখ্যা", "maturity": "পরিপক্বতা সংখ্যা",
        "pinnacles": "শিখর চক্র", "challenges": "চ্যালেঞ্জ",
        "method": "পদ্ধতি", "name number": "নাম সংখ্যা",
        "Mantra (Devanagari):": "মন্ত্র (দেবনাগরী):",
        "Bengali:": "বাংলা:",
        "Roman pronunciation:": "রোমান উচ্চারণ:",
        "Meaning:": "অর্থ:",
        "house ": "ভাব ",
        "Sun": "সূর্য", "Moon": "চন্দ্র", "Mars": "মঙ্গল", "Mercury": "বুধ",
        "Jupiter": "বৃহস্পতি", "Venus": "শুক্র", "Saturn": "শনি",
        "Aries": "মেষ", "Taurus": "বৃষ", "Gemini": "মিথুন", "Cancer": "কর্কট",
        "Leo": "সিংহ", "Virgo": "কন্যা", "Libra": "তুলা", "Scorpio": "বৃশ্চিক",
        "Sagittarius": "ধনু", "Capricorn": "মকর", "Aquarius": "কুম্ভ", "Pisces": "মীন",
        "Location mode: Online only (internet connection required).": "অবস্থানের ধরন: শুধুমাত্র অনলাইন (ইন্টারনেট সংযোগ প্রয়োজন)।",
    },
    "hi": {
        "Supportive in this simplified natal model.": "इस सरल जन्म-कुंडली मॉडल में सहायक।",
        "requires deliberate attention.": "इस पर सचेत ध्यान देना उपयोगी होगा।",
        "Strengths develop through consistent effort; no standout placement is flagged.": "निरंतर प्रयास से क्षमताएँ विकसित होती हैं; कोई प्रमुख सहायक स्थिति चिह्नित नहीं हुई।",
        "No major weakness is flagged by this simplified model.": "इस सरल मॉडल में कोई बड़ी कमजोरी चिह्नित नहीं हुई।",
        "No major challenge is flagged by this simplified model.": "इस सरल मॉडल में कोई बड़ी चुनौती चिह्नित नहीं हुई।",
        "Avoid overcommitment; review practical constraints before major decisions.": "अत्यधिक प्रतिबद्धता से बचें; बड़े निर्णय से पहले व्यावहारिक सीमाओं की समीक्षा करें।",
        "Birth numerology: life path ": "जन्म अंक-ज्योतिष: जीवन पथ अंक ",
        "; personal-year cycle shown below.": "; व्यक्तिगत वर्ष चक्र नीचे दिया गया है।",
        "Birth numerology input unavailable; numerology cycle omitted.": "जन्म अंक-ज्योतिष जानकारी उपलब्ध नहीं; अंक चक्र शामिल नहीं किया गया।",
        "supportive in this simplified model.": "इस सरल मॉडल में सहायक।",
        "may merit reflection; not a prediction.": "विचार योग्य हो सकता है; यह भविष्यवाणी नहीं है।",
        "routines, service and manageable challenges": "दिनचर्या, सेवा और संभालने योग्य चुनौतियाँ",
        "change, uncertainty and shared resources": "परिवर्तन, अनिश्चितता और साझा संसाधन",
        "rest, expenses and personal boundaries": "विश्राम, खर्च और व्यक्तिगत सीमाएँ",
        "traditional symbolism only": "केवल पारंपरिक प्रतीकात्मक अर्थ",
        "Left hand": "बायाँ हाथ", "Right hand": "दायाँ हाथ",
        "not observed": "अवलोकन नहीं किया गया",
        "Hand shape": "हाथ का आकार", "Life line": "जीवन रेखा", "Head line": "मस्तिष्क रेखा",
        "Heart line": "हृदय रेखा", "Fate line": "भाग्य रेखा", "Thumb": "अंगूठा",
        "Fingers": "उँगलियाँ",
        "Hand_shape": "हाथ का आकार", "Life_line": "जीवन रेखा", "Head_line": "मस्तिष्क रेखा",
        "Heart_line": "हृदय रेखा", "Fate_line": "भाग्य रेखा",
        "Detailed Numerology Report": "विस्तृत अंक ज्योतिष रिपोर्ट",
        "Detailed Palmistry Report": "विस्तृत हस्तरेखा रिपोर्ट",
        "Pythagorean": "पाइथागोरियन", "Chaldean": "कैल्डियन",
        "Indian Ank Jyotish": "भारतीय अंक ज्योतिष",
        "life path": "जीवन पथ अंक", "birth number": "जन्मांक",
        "personal year": "व्यक्तिगत वर्ष", "personal month": "व्यक्तिगत माह",
        "expression": "अभिव्यक्ति अंक", "soul urge": "आत्म-प्रेरणा अंक",
        "personality": "व्यक्तित्व अंक", "maturity": "परिपक्वता अंक",
        "pinnacles": "शिखर चक्र", "challenges": "चुनौतियाँ",
        "method": "पद्धति", "name number": "नाम अंक",
        "Mantra (Devanagari):": "मंत्र (देवनागरी):",
        "Bengali:": "बंगाली:",
        "Roman pronunciation:": "रोमन उच्चारण:",
        "Meaning:": "अर्थ:",
        "house ": "भाव ",
        "Sun": "सूर्य", "Moon": "चन्द्र", "Mars": "मंगल", "Mercury": "बुध",
        "Jupiter": "बृहस्पति", "Venus": "शुक्र", "Saturn": "शनि",
        "Aries": "मेष", "Taurus": "वृषभ", "Gemini": "मिथुन", "Cancer": "कर्क",
        "Leo": "सिंह", "Virgo": "कन्या", "Libra": "तुला", "Scorpio": "वृश्चिक",
        "Sagittarius": "धनु", "Capricorn": "मकर", "Aquarius": "कुंभ", "Pisces": "मीन",
        "Location mode: Online only (internet connection required).": "स्थान मोड: केवल ऑनलाइन (इंटरनेट कनेक्शन आवश्यक)।",
    },
}


def localize_report_output(value, language="en"):
    """Translate known legacy English output labels; preserve numeric/calculated data."""
    code = language if language in ("en", "bn", "hi") else "en"
    if not value:
        return value
    result = normalize_unicode(value)
    if code == "en":
        return result
    for source, translated in _TRANSLATIONS[code].items():
        result = result.replace(source, translated)
    # Translate common machine-generated field names while leaving entered values intact.
    for source, translated in (
        ("life_path", "জীবনপথ সংখ্যা" if code == "bn" else "जीवन पथ अंक"),
        ("birth_number", "জন্ম সংখ্যা" if code == "bn" else "जन्मांक"),
        ("personal_year", "ব্যক্তিগত বছর" if code == "bn" else "व्यक्तिगत वर्ष"),
        ("personal_month", "ব্যক্তিগত মাস" if code == "bn" else "व्यक्तिगत माह"),
        ("soul_urge", "আত্মপ্রেরণা" if code == "bn" else "आत्म-प्रेरणा"),
        ("hand_shape", "হাতের আকৃতি" if code == "bn" else "हाथ का आकार"),
        ("life_line", "জীবনরেখা" if code == "bn" else "जीवन रेखा"),
        ("head_line", "মস্তিষ্করেখা" if code == "bn" else "मस्तिष्क रेखा"),
        ("heart_line", "হৃদয়রেখা" if code == "bn" else "हृदय रेखा"),
        ("fate_line", "ভাগ্যরেখা" if code == "bn" else "भाग्य रेखा"),
    ):
        result = result.replace(source, translated)
    return result
