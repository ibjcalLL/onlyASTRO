"""Evidence-labelled synthesis of JyotiSangam's three reading domains.

Traditional systems are presented as cultural interpretations, not validated
predictions. Numerology and palm observations are never assigned fake scores.
"""
from datetime import date

from core.comparative_readings import (
    calculate_numerology, compare_palms, palm_input_status,
)

from core.integrated_engine import build_integrated_comparison

LABELS = {
    "en": {
        "integrated": "COMPARATIVE COMBINED INTEGRATED ANALYSIS",
        "coverage_label": "Evidence coverage",
        "agreement_rule_label": "Agreement rule",
        "shared_themes_label": "Themes echoed by at least two distinct domains",
        "single_themes_label": "Single-domain themes (not cross-confirmed)",
        "evidence_trail_label": "Domain evidence trail",
        "no_shared_theme": "No shared theme is currently supported by two distinct domains. This is not a negative finding; cross-domain agreement is not established from the supplied inputs.",
        "title": "UNIFIED THREE-SYSTEM ASSESSMENT",
        "strong": "COMBINED STRONG POINTS",
        "weak": "COMBINED WEAK POINTS",
        "problems": "PROBLEM AREAS TO WATCH",
        "agreement": "CROSS-SYSTEM COMPARISON",
        "numerology": "NUMEROLOGY — EIGHT CORE LENSES + EXTENDED CYCLES",
        "palm": "PALMISTRY — LEFT + RIGHT HANDS",
        "remedies": "TRADITIONAL YANTRA & MANTRA GUIDANCE",
        "note": "Cultural and spiritual reflection only; not a scientific prediction, diagnosis, probability, or guarantee.",
        "partial": "Partial report: one or more reading domains have no usable input. Missing evidence is not interpreted as a negative result.",
        "no_strong": "No clear supportive placement was flagged by the simplified astrology model.",
        "no_weak": "No clear challenging placement was flagged by the simplified astrology model.",
        "no_problem": "No specific problem area is established by the available simplified indicators.",
        "same_number": "Pythagorean life-path and Indian bhagyank share the same birth-date digit-sum input; they are not independent confirmation.",
        "different_number": "Birth-date methods return different core values. This is a method difference, not a factual contradiction.",
        "name_unavailable": "Native-script name calculations require the corresponding Hebrew, Greek, Bengali or Devanagari characters; birth-date calculations remain available.",
        "palm_pending": "Palmistry is incomplete: provide observations for both hands or explicitly skip a hand. No palm feature has been inferred.",
        "palm_ready": "Both hands contain user-entered observations. These are descriptions, not automated image findings or predictions.",
        "no_shared_scale": "The three domains use different kinds of evidence and have no validated common scoring scale. No combined probability or certainty score is calculated.",
        "astro_basis": "Astrology indicators from the simplified chart model:",
        "number_basis": "Numerology outputs are shown as tradition-specific values; they are not classified as objectively good or bad.",
        "palm_basis": "Palmistry records only the features the user selected. An unobserved or skipped feature remains unknown.",
        "remedy_limit": "Only Indian Ank Jyotish Moolank/Bhagyank may add a traditional number–graha association to a matching astrology remedy. Hebrew, Greek and Katapayadi totals receive separate textual guidance, not invented planetary remedies. Palm observations are not converted into planetary remedies.",
        "remedy_basis": "Traditional association only; optional devotional practice. Do not spend beyond your means or replace professional advice.",
        "left": "Left hand",
        "right": "Right hand",
        "skipped": "skipped / not observed",
        "no_remedy": "No remedy was selected by the available calculation.",
    },
    "bn": {
        "integrated": "সমন্বিত তুলনামূলক বিশ্লেষণ",
        "coverage_label": "প্রমাণের পরিধি",
        "agreement_rule_label": "মিল নির্ধারণের নিয়ম",
        "shared_themes_label": "অন্তত দুটি পৃথক পদ্ধতিতে প্রতিফলিত বিষয়",
        "single_themes_label": "একক পদ্ধতির বিষয় (অন্য পদ্ধতিতে নিশ্চিত নয়)",
        "evidence_trail_label": "প্রতিটি পদ্ধতির প্রমাণ",
        "no_shared_theme": "প্রদত্ত তথ্য থেকে দুটি পৃথক পদ্ধতিতে সমর্থিত কোনো অভিন্ন বিষয় পাওয়া যায়নি। এটি নেতিবাচক ফল নয়; আন্তঃপদ্ধতিগত মিল প্রতিষ্ঠিত হয়নি।",
        "title": "তিন পদ্ধতির সমন্বিত মূল্যায়ন",
        "strong": "সমন্বিত শক্তিশালী দিক",
        "weak": "সমন্বিত দুর্বল দিক",
        "problems": "যে সমস্যার ক্ষেত্রে সতর্ক থাকবেন",
        "agreement": "তিন পদ্ধতির তুলনামূলক বিশ্লেষণ",
        "numerology": "সংখ্যাতত্ত্ব — আটটি মূল দৃষ্টিভঙ্গি ও বর্ধিত চক্র",
        "palm": "হস্তরেখা — বাম ও ডান হাত",
        "remedies": "ঐতিহ্যগত যন্ত্র ও মন্ত্রের নির্দেশনা",
        "note": "শুধুমাত্র সাংস্কৃতিক ও আধ্যাত্মিক ভাবনার জন্য; বৈজ্ঞানিক ভবিষ্যদ্বাণী, রোগনির্ণয়, সম্ভাবনা বা নিশ্চয়তা নয়।",
        "partial": "আংশিক প্রতিবেদন: এক বা একাধিক পদ্ধতির ব্যবহারযোগ্য তথ্য নেই। অনুপস্থিত তথ্যকে নেতিবাচক ফল হিসেবে ব্যাখ্যা করা হয়নি।",
        "no_strong": "সরলীকৃত জ্যোতিষ মডেলে স্পষ্ট সহায়ক অবস্থান চিহ্নিত হয়নি।",
        "no_weak": "সরলীকৃত জ্যোতিষ মডেলে স্পষ্ট চ্যালেঞ্জিং অবস্থান চিহ্নিত হয়নি।",
        "no_problem": "উপলব্ধ সরলীকৃত সূচক থেকে নির্দিষ্ট সমস্যা প্রতিষ্ঠিত হয়নি।",
        "same_number": "পাইথাগোরীয় লাইফ-পাথ ও ভারতীয় ভাগ্যাঙ্ক একই জন্মতারিখের অঙ্ক-যোগ ব্যবহার করে; এগুলি স্বাধীন প্রমাণ নয়।",
        "different_number": "জন্মতারিখ-ভিত্তিক পদ্ধতিতে ভিন্ন মূল সংখ্যা এসেছে। এটি পদ্ধতির পার্থক্য, বাস্তব ঘটনার বিরোধ নয়।",
        "name_unavailable": "হিব্রু, গ্রিক, বাংলা বা দেবনাগরী নাম-ভিত্তিক গণনার জন্য সংশ্লিষ্ট লিপির অক্ষর প্রয়োজন; জন্মতারিখের গণনা আলাদাভাবে দেখানো হয়েছে।",
        "palm_pending": "হস্তরেখার তথ্য অসম্পূর্ণ: দুই হাতের পর্যবেক্ষণ দিন অথবা কোনো হাত বাদ দিন। কোনো বৈশিষ্ট্য অনুমান করা হয়নি।",
        "palm_ready": "দুই হাতের পর্যবেক্ষণ ব্যবহারকারী নিজে দিয়েছেন। এগুলি বর্ণনা, স্বয়ংক্রিয় ছবি বিশ্লেষণ বা ভবিষ্যদ্বাণী নয়।",
        "no_shared_scale": "তিনটি পদ্ধতিতে ভিন্ন ধরনের তথ্য ব্যবহৃত হয়; যাচাইকৃত অভিন্ন স্কোরিং পদ্ধতি নেই। সম্মিলিত সম্ভাবনা বা নিশ্চয়তার স্কোর তৈরি করা হয় না।",
        "astro_basis": "সরলীকৃত জ্যোতিষ মডেলের সূচক:",
        "number_basis": "সংখ্যাতত্ত্বের ফল নিজ নিজ ঐতিহ্যের সংখ্যা হিসেবে দেখানো হয়েছে; বস্তুনিষ্ঠভাবে ভালো বা খারাপ বলা হয়নি।",
        "palm_basis": "হস্তরেখায় কেবল ব্যবহারকারীর নির্বাচিত বৈশিষ্ট্য রাখা হয়েছে। দেখা না-হওয়া বা বাদ দেওয়া বৈশিষ্ট্য অজানা।",
        "remedy_limit": "বিদ্যমান জ্যোতিষ প্রতিকারের সঙ্গে মিললে সংখ্যাতত্ত্বের ঐতিহ্যগত সংখ্যা-গ্রহ সম্পর্ক সহায়ক তথ্য হিসেবে দেখানো যেতে পারে। নির্ভরযোগ্য অভিন্ন সম্পর্ক না থাকায় হাতের পর্যবেক্ষণ থেকে গ্রহভিত্তিক প্রতিকার নির্ধারণ করা হয় না।",
        "remedy_basis": "শুধুমাত্র ঐতিহ্যগত সম্পর্ক; ঐচ্ছিক ভক্তিমূলক অনুশীলন। সামর্থ্যের বাইরে ব্যয় করবেন না বা পেশাগত পরামর্শের বিকল্প করবেন না।",
        "left": "বাম হাত",
        "right": "ডান হাত",
        "skipped": "বাদ দেওয়া হয়েছে / পর্যবেক্ষণ করা হয়নি",
        "no_remedy": "উপলব্ধ গণনা থেকে কোনো প্রতিকার নির্বাচন করা হয়নি।",
    },
    "hi": {
        "integrated": "तुलनात्मक संयुक्त एकीकृत विश्लेषण",
        "coverage_label": "साक्ष्य कवरेज",
        "agreement_rule_label": "सहमति का नियम",
        "shared_themes_label": "कम-से-कम दो अलग प्रणालियों में प्रतिध्वनित विषय",
        "single_themes_label": "एकल-प्रणाली विषय (अन्य से पुष्ट नहीं)",
        "evidence_trail_label": "प्रणाली-वार साक्ष्य विवरण",
        "no_shared_theme": "दिए गए इनपुट से दो अलग प्रणालियों द्वारा समर्थित कोई साझा विषय नहीं मिला। यह नकारात्मक निष्कर्ष नहीं है; उपलब्ध जानकारी से अंतर-प्रणाली सहमति स्थापित नहीं हुई।",
        "title": "तीनों प्रणालियों का संयुक्त आकलन",
        "strong": "संयुक्त मजबूत पक्ष",
        "weak": "संयुक्त कमजोर पक्ष",
        "problems": "ध्यान देने योग्य समस्या क्षेत्र",
        "agreement": "तीनों प्रणालियों की तुलनात्मक समीक्षा",
        "numerology": "अंक ज्योतिष — आठ मुख्य दृष्टिकोण और विस्तारित चक्र",
        "palm": "हस्तरेखा — बायाँ और दायाँ हाथ",
        "remedies": "पारंपरिक यंत्र और मंत्र मार्गदर्शन",
        "note": "केवल सांस्कृतिक और आध्यात्मिक चिंतन हेतु; वैज्ञानिक भविष्यवाणी, निदान, संभावना या गारंटी नहीं।",
        "partial": "आंशिक रिपोर्ट: एक या अधिक प्रणालियों का उपयोगी इनपुट उपलब्ध नहीं है। अनुपस्थित जानकारी को नकारात्मक परिणाम नहीं माना गया है।",
        "no_strong": "सरल ज्योतिष मॉडल में कोई स्पष्ट सहायक स्थिति नहीं मिली।",
        "no_weak": "सरल ज्योतिष मॉडल में कोई स्पष्ट चुनौतीपूर्ण स्थिति नहीं मिली।",
        "no_problem": "उपलब्ध सरल संकेतों से कोई विशिष्ट समस्या स्थापित नहीं होती।",
        "same_number": "पाइथागोरियन लाइफ-पाथ और भारतीय भाग्यांक एक ही जन्म-तिथि अंक-योग पर आधारित हैं; ये स्वतंत्र पुष्टि नहीं हैं।",
        "different_number": "जन्म-तिथि पद्धतियों में अलग मूल अंक मिले। यह पद्धति का अंतर है, वास्तविक घटना का विरोध नहीं।",
        "name_unavailable": "हिब्रू, यूनानी, बंगाली या देवनागरी नाम-आधारित गणना के लिए संबंधित लिपि के अक्षर आवश्यक हैं; जन्म-तिथि की गणनाएँ अलग से दिखाई गई हैं।",
        "palm_pending": "हस्तरेखा जानकारी अधूरी है: दोनों हाथों के अवलोकन दें या किसी हाथ को छोड़ें। कोई विशेषता अनुमान से नहीं जोड़ी गई।",
        "palm_ready": "दोनों हाथों के अवलोकन उपयोगकर्ता ने स्वयं दिए हैं। ये विवरण हैं, स्वचालित फोटो विश्लेषण या भविष्यवाणी नहीं।",
        "no_shared_scale": "तीनों प्रणालियाँ अलग प्रकार के प्रमाण उपयोग करती हैं और कोई मान्य साझा स्कोरिंग पैमाना नहीं है। संयुक्त संभावना या निश्चितता स्कोर नहीं बनाया जाता।",
        "astro_basis": "सरल ज्योतिष मॉडल के संकेत:",
        "number_basis": "अंक-ज्योतिष के परिणाम परंपरा-विशिष्ट संख्याओं के रूप में दिखाए गए हैं; इन्हें वस्तुनिष्ठ रूप से अच्छा या बुरा नहीं कहा गया है।",
        "palm_basis": "हस्तरेखा में केवल उपयोगकर्ता द्वारा चुनी गई विशेषताएँ दर्ज हैं। अनदेखी या छोड़ी गई विशेषता अज्ञात रहती है।",
        "remedy_limit": "जहाँ मौजूदा ज्योतिष उपाय से मेल हो, वहाँ अंक-ज्योतिष का पारंपरिक अंक–ग्रह संबंध सहायक संदर्भ के रूप में दिखाया जा सकता है। विश्वसनीय साझा मानचित्रण न होने के कारण हथेली के अवलोकनों से ग्रह-आधारित उपाय नहीं निकाले जाते।",
        "remedy_basis": "केवल पारंपरिक संबंध; वैकल्पिक भक्ति-अभ्यास। अपनी क्षमता से अधिक खर्च न करें और इसे पेशेवर सलाह का विकल्प न मानें।",
        "left": "बायाँ हाथ",
        "right": "दायाँ हाथ",
        "skipped": "छोड़ा गया / अवलोकन नहीं किया गया",
        "no_remedy": "उपलब्ध गणना से कोई उपाय नहीं चुना गया।",
    },
}

PALM_LENSES = (
    "Hasta Samudrika (Indian tradition)", "Chinese Shou Xiang",
    "Western Cheiromancy", "Cheiro-style hand reading",
    "Benham-style hand analysis", "Modern descriptive hand morphology",
)
NUMBER_LORDS = {
    1: "Sun", 2: "Moon", 3: "Jupiter", 4: "Rahu", 5: "Mercury",
    6: "Venus", 7: "Ketu", 8: "Saturn", 9: "Mars",
}


def _observed(hand):
    return {
        key: value for key, value in (hand or {}).items()
        if value not in ("not_observed", "not_assessed", "unclear", None, [], "")
    }


def build_cross_system_remedies(numerology, palm_inputs, astrology_remedies):
    """Annotate existing astrology remedies only with Indian Ank Jyotish links.

    Pythagorean, Hebrew, Greek and Katapayadi totals are not silently mapped
    to Vedic grahas. Native-script systems receive their own scoped guidance
    from core.native_numerology.numerology_specific_remedies.
    """
    numbers = set()
    if numerology:
        method = "Indian Ank Jyotish (birth-number layer)"
        for key in ("moolank", "bhagyank"):
            value = numerology.get(method, {}).get(key)
            if isinstance(value, int) and value in NUMBER_LORDS:
                numbers.add(value)
    associated = {NUMBER_LORDS[number] for number in numbers}
    output = []
    for item in astrology_remedies or []:
        row = dict(item)
        planet = row.get("planet")
        matched = planet in associated
        row["numerology_association"] = matched
        row["numerology_remedy_basis"] = [
            {"number": number, "basis": basis}
            for number, basis in (
                (numerology.get("Indian Ank Jyotish (birth-number layer)", {}).get("moolank"), "moolank"),
                (numerology.get("Indian Ank Jyotish (birth-number layer)", {}).get("bhagyank"), "bhagyank"),
            )
            if isinstance(number, int) and NUMBER_LORDS.get(number) == planet
        ] if numerology else []
        row["basis"] = (
            "Indian Ank Jyotish Moolank/Bhagyank association; optional traditional context."
            if matched else
            "Astrology candidate only; no matching Indian Ank Jyotish association."
        )
        output.append(row)
    output.sort(key=lambda item: (not item["numerology_association"], item.get("planet", "")))
    return output[:3]


INTEGRATED_COPY = {
    "en": {"domains":{"Astronomy":"Astronomy","Astrology":"Astrology","Numerology":"Numerology","Palmistry":"Palmistry"},"coverage":"domains supplied usable evidence","rule":"A theme is cross-tradition only when at least two distinct interpretive traditions contain it. Astronomy contributes measured coordinates and provenance, not symbolic votes.","missing":"no usable input","limits":"Interpretation limits:"},
    "bn": {"domains":{"Astronomy":"জ্যোতির্বিজ্ঞান","Astrology":"জ্যোতিষ","Numerology":"সংখ্যাতত্ত্ব","Palmistry":"হস্তরেখা"},"coverage":"টি পদ্ধতিতে ব্যবহারযোগ্য প্রমাণ রয়েছে","rule":"অন্তত দুটি পৃথক ব্যাখ্যামূলক পদ্ধতিতে একই বিষয় থাকলেই আন্তঃপদ্ধতিগত মিল ধরা হয়। জ্যোতির্বিজ্ঞান প্রতীকী মত নয়, পরিমাপ করা স্থানাঙ্ক ও উৎস-তথ্য দেয়।","missing":"ব্যবহারযোগ্য তথ্য নেই","limits":"ব্যাখ্যার সীমাবদ্ধতা:"},
    "hi": {"domains":{"Astronomy":"खगोल विज्ञान","Astrology":"ज्योतिष","Numerology":"अंक ज्योतिष","Palmistry":"हस्तरेखा"},"coverage":"प्रणालियों में उपयोगी साक्ष्य उपलब्ध हैं","rule":"किसी विषय को अंतर-परंपरा सहमति तभी माना जाता है जब कम-से-कम दो अलग व्याख्यात्मक परंपराओं में वह मौजूद हो। खगोल विज्ञान प्रतीकात्मक मत नहीं, मापे गए निर्देशांक और स्रोत विवरण देता है।","missing":"उपयोगी इनपुट उपलब्ध नहीं","limits":"व्याख्या की सीमाएँ:"},
}


def build_unified_section(chart, numerology, palms, remedy_list, lang="en"):
    """Build a localized report using only available, shape-validated evidence."""
    lang = lang if lang in LABELS else "en"
    t = LABELS[lang]
    chart = chart if isinstance(chart, dict) else {}
    numerology = numerology if isinstance(numerology, dict) else None
    palms = palms if isinstance(palms, dict) else {}
    remedy_list = [
        item for item in (remedy_list if isinstance(remedy_list, (list, tuple)) else [])
        if isinstance(item, dict)
    ]
    left, right = palms.get("left", {}), palms.get("right", {})
    status = palm_input_status(left, right)
    import math
    raw_strength_rows = chart.get("strength_rows", [])
    valid_strength_rows = []
    if isinstance(raw_strength_rows, (list, tuple)):
        for row in raw_strength_rows:
            if not isinstance(row, dict):
                continue
            score = row.get("score", 0)
            if isinstance(score, bool) or not isinstance(score, (int, float)) or not math.isfinite(score):
                continue
            valid_strength_rows.append(row)
    strengths = [r for r in valid_strength_rows if r["score"] >= 2]
    weaknesses = [r for r in valid_strength_rows if r["score"] <= -1]
    problems = [r for r in weaknesses if r.get("house") in (6, 8, 12)]
    lines = [f"[b]{t['title']}[/b]", "", f"[b]{t['strong']}[/b]"]
    lines.extend(
        f"• Astrology: {r.get('planet', 'Unknown planet')} in {r.get('sign', 'unknown sign')} (house {r.get('house', 'unknown')}) — supportive in this simplified model."
        for r in strengths[:3]
    )
    if not strengths:
        lines.append("• " + t["no_strong"])
    lines.extend(["", f"[b]{t['weak']}[/b]"])
    lines.extend(
        f"• Astrology: {r.get('planet', 'Unknown planet')} in {r.get('sign', 'unknown sign')} (house {r.get('house', 'unknown')}) — may merit reflection; not a prediction."
        for r in weaknesses[:3]
    )
    if not weaknesses:
        lines.append("• " + t["no_weak"])
    lines.extend(["", f"[b]{t['problems']}[/b]"])
    themes = {
        6: "routines, service and manageable challenges",
        8: "change, uncertainty and shared resources",
        12: "rest, expenses and personal boundaries",
    }
    lines.extend(
        f"• House {r['house']} / {r['planet']}: reflect on {themes[r['house']]} (traditional symbolism only)."
        for r in problems[:3]
    )
    if not problems:
        lines.append("• " + t["no_problem"])

    lines.extend(["", f"[b]{t['agreement']}[/b]", "• " + t["astro_basis"]])
    lines.append("• " + (t["palm_ready"] if status["ready"] else t["palm_pending"]))
    lines.append("• " + t["no_shared_scale"])
    if not status["ready"] or not numerology:
        lines.append("• " + t["partial"])
    if numerology:
        p = numerology.get("Pythagorean", {})
        i = numerology.get("Indian Ank Jyotish (birth-number layer)", {})
        if p.get("life_path") == i.get("bhagyank") and p.get("life_path") is not None:
            lines.append("• " + t["same_number"])
        elif p.get("life_path") is not None and i.get("bhagyank") is not None:
            lines.append("• " + t["different_number"])
    else:
        lines.append("• " + t["name_unavailable"])
    if numerology and not any((
        numerology.get("Pythagorean", {}).get("expression"),
        numerology.get("Chaldean", {}).get("name_number"),
        numerology.get("Hebrew Gematria", {}).get("total"),
        numerology.get("Greek Isopsephy", {}).get("total"),
        numerology.get("Native Bengali numerology", {}).get("encoded_number"),
        numerology.get("Native Devanagari/Sanskrit numerology", {}).get("encoded_number"),
    )):
        lines.append("• " + t["name_unavailable"])

    lines.extend(["", f"[b]{t['numerology']}[/b]"])
    if numerology:
        lines.append("• " + t["number_basis"])
        for method, values in numerology.items():
            details = []
            if isinstance(values, list):
                lines.append(f"• {method}: " + ("; ".join(map(str, values)) if values else "not available"))
                continue
            if not isinstance(values, dict):
                lines.append(f"• {method}: {values}")
                continue
            for key, value in values.items():
                if key == "method":
                    continue
                if isinstance(value, dict):
                    value = ", ".join(f"{k}:{v}" for k, v in value.items())
                elif isinstance(value, list):
                    value = ", ".join(map(str, value))
                details.append(f"{key.replace('_', ' ')}={value}")
            lines.append(f"• {method}: " + ("; ".join(details) if details else "not available"))
    else:
        lines.append("• " + t["name_unavailable"])

    lines.extend(["", f"[b]{t['palm']}[/b]", "• " + t["palm_basis"]])
    for lens in PALM_LENSES:
        lines.append("• " + lens + ": comparative label; not a separate validated interpretation engine.")
    for hand_label, hand in ((t["left"], left), (t["right"], right)):
        values = _observed(hand)
        rendered = "; ".join(f"{key.replace('_', ' ')}: {value}" for key, value in values.items())
        lines.append("• " + hand_label + ": " + (rendered or t["skipped"]))

    lines.extend(["", f"[b]{t['remedies']}[/b]", "• " + t["remedy_limit"]])
    if remedy_list:
        for item in remedy_list:
            lines.append(f"• {item.get('planet', 'Traditional focus')}: {item.get('yantra', '')}")
            if item.get("numerology_association"):
                lines.append("  Numerology: matching traditional birth-number association; not independent proof.")
            mantra = item.get("mantra", ("", "", "", ""))
            if mantra:
                lines.extend([
                    "  Sanskrit: " + str(mantra[0]),
                    "  Bengali: " + str(mantra[1]),
                    "  Roman: " + str(mantra[2]),
                    "  Meaning: " + str(mantra[3]),
                ])
    else:
        lines.append("• " + t["no_remedy"])
    lines.extend(["• " + t["remedy_basis"], "", t["note"]])
    integrated = build_integrated_comparison(chart, numerology, palms)
    lines.extend(["", "[b]" + t["integrated"] + "[/b]"])
    copy = INTEGRATED_COPY[lang]
    lines.append(t["coverage_label"] + ": " + str(integrated["available_domains"]) + "/4 " + copy["coverage"])
    lines.append(t["agreement_rule_label"] + ": " + copy["rule"])
    if integrated["shared_themes"]:
        lines.append(t["shared_themes_label"] + ":")
        for item in integrated["shared_themes"]:
            domain_names = [copy["domains"].get(name, name) for name in item["domains"]]
            lines.append("• " + item["label"] + " — " + ", ".join(domain_names)
                         + " (" + str(item["agreement_count"]) + "/3)")
    else:
        lines.append(t["no_shared_theme"])
    if integrated["single_domain_themes"]:
        lines.append(t["single_themes_label"] + ":")
        for item in integrated["single_domain_themes"][:12]:
            domain_names = [copy["domains"].get(name, name) for name in item["domains"]]
            lines.append("• " + item["label"] + " — " + ", ".join(domain_names))
    lines.append(t["evidence_trail_label"] + ":")
    for domain, details in integrated["domains"].items():
        domain_name = copy["domains"].get(domain, domain)
        evidence = "; ".join(details["evidence"]) if details["evidence"] else copy["missing"]
        lines.append("• " + domain_name + ": " + evidence)
    lines.append(copy["limits"])
    for limitation in integrated["limitations"]:
        lines.append("• " + limitation)
    return "\n".join(lines)


def calculate_report_inputs(name, birth_date, left_palm=None, right_palm=None):
    """Return numerology and validated bilateral observations."""
    try:
        numerology = calculate_numerology(name, date.fromisoformat(birth_date))
    except (ValueError, TypeError):
        numerology = None
    validated = compare_palms(left_palm or {}, right_palm or {})
    return numerology, {
        "left": validated["Western Cheiromancy"]["left"],
        "right": validated["Western Cheiromancy"]["right"],
    }
