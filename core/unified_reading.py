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
        "name_unavailable": "Name-based numerology is unavailable because this name has no Latin letters; birth-date calculations are still shown. Reviewed Bengali/Devanagari transliteration is not implemented.",
        "palm_pending": "Palmistry is incomplete: provide observations for both hands or explicitly skip a hand. No palm feature has been inferred.",
        "palm_ready": "Both hands contain user-entered observations. These are descriptions, not automated image findings or predictions.",
        "no_shared_scale": "The three domains use different kinds of evidence and have no validated common scoring scale. No combined probability or certainty score is calculated.",
        "astro_basis": "Astrology indicators from the simplified chart model:",
        "number_basis": "Numerology outputs are shown as tradition-specific values; they are not classified as objectively good or bad.",
        "palm_basis": "Palmistry records only the features the user selected. An unobserved or skipped feature remains unknown.",
        "remedy_limit": "Numerology may add a traditional number–planet association where the existing astrology remedy already matches. Palm observations are not converted into planetary remedies because no reliable shared mapping is implemented.",
        "remedy_basis": "Traditional association only; optional devotional practice. Do not spend beyond your means or replace professional advice.",
        "left": "Left hand",
        "right": "Right hand",
        "skipped": "skipped / not observed",
        "no_remedy": "No remedy was selected by the available calculation.",
    },
    "bn": {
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
        "name_unavailable": "নামে লাতিন অক্ষর না থাকায় নাম-ভিত্তিক গণনা সম্ভব হয়নি; জন্মতারিখের গণনা দেখানো হয়েছে। যাচাইকৃত বাংলা/দেবনাগরী রূপান্তর এখনও যুক্ত হয়নি।",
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
        "name_unavailable": "नाम में लैटिन अक्षर न होने के कारण नाम-आधारित गणना उपलब्ध नहीं है; जन्म-तिथि की गणनाएँ फिर भी दिखाई गई हैं। सत्यापित बंगाली/देवनागरी लिप्यंतरण अभी लागू नहीं है।",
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
    1: "Sun", 2: "Moon", 3: "Jupiter", 5: "Mercury",
    6: "Venus", 8: "Saturn", 9: "Mars",
}


def _observed(hand):
    return {
        key: value for key, value in (hand or {}).items()
        if value not in ("not_observed", "unclear", None, [], "")
    }


def build_cross_system_remedies(numerology, palm_inputs, astrology_remedies):
    """Add transparent numerology context to existing astrology remedy candidates.

    This does not invent a palm-to-planet mapping. Only the app's existing,
    curated Yantra/mantra catalogue can be returned.
    """
    numbers = set()
    if numerology:
        for method, key in (
            ("Pythagorean", "life_path"),
            ("Indian Ank Jyotish (birth-number layer)", "moolank"),
            ("Indian Ank Jyotish (birth-number layer)", "bhagyank"),
        ):
            value = numerology.get(method, {}).get(key)
            if isinstance(value, int) and value in NUMBER_LORDS:
                numbers.add(value)
    associated = {NUMBER_LORDS[n] for n in numbers}
    output = []
    for item in astrology_remedies or []:
        planet = item.get("planet")
        row = dict(item)
        row["numerology_association"] = planet in associated
        row["basis"] = (
            "Astrology candidate with a matching traditional birth-number association."
            if planet in associated else
            "Astrology candidate only; no matching supported birth-number association."
        )
        output.append(row)
    output.sort(key=lambda item: (not item["numerology_association"], item.get("planet", "")))
    return output[:3]


def build_unified_section(chart, numerology, palms, remedy_list, lang="en"):
    """Build a localized report using only available evidence."""
    lang = lang if lang in LABELS else "en"
    t = LABELS[lang]
    palms = palms or {}
    left, right = palms.get("left", {}), palms.get("right", {})
    status = palm_input_status(left, right)
    strengths = [r for r in chart.get("strength_rows", []) if r.get("score", 0) >= 2]
    weaknesses = [r for r in chart.get("strength_rows", []) if r.get("score", 0) <= -1]
    problems = [r for r in weaknesses if r.get("house") in (6, 8, 12)]
    lines = [f"[b]{t['title']}[/b]", "", f"[b]{t['strong']}[/b]"]
    lines.extend(
        f"• Astrology: {r['planet']} in {r['sign']} (house {r['house']}) — supportive in this simplified model."
        for r in strengths[:3]
    )
    if not strengths:
        lines.append("• " + t["no_strong"])
    lines.extend(["", f"[b]{t['weak']}[/b]"])
    lines.extend(
        f"• Astrology: {r['planet']} in {r['sign']} (house {r['house']}) — may merit reflection; not a prediction."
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
        numerology.get("Hebrew Gematria (Latin proxy)", {}).get("name_total"),
        numerology.get("Greek Isopsephy (Latin proxy)", {}).get("name_total"),
    )):
        lines.append("• " + t["name_unavailable"])

    lines.extend(["", f"[b]{t['numerology']}[/b]"])
    if numerology:
        lines.append("• " + t["number_basis"])
        for method, values in numerology.items():
            details = []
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
    lines.extend(["", "[b]COMPARATIVE COMBINED INTEGRATED ANALYSIS[/b]"])
    lines.append("Evidence coverage: " + integrated["coverage"])
    lines.append(integrated["agreement_rule"])
    if integrated["shared_themes"]:
        lines.append("Themes echoed by at least two distinct domains:")
        for item in integrated["shared_themes"]:
            lines.append("• " + item["label"] + " — " + ", ".join(item["domains"])
                         + " (" + str(item["agreement_count"]) + "/3 domains)")
    else:
        lines.append("No shared theme is currently supported by two distinct domains. This is not a negative finding; cross-domain agreement is not established from the supplied inputs.")
    if integrated["single_domain_themes"]:
        lines.append("Single-domain themes (not cross-confirmed):")
        for item in integrated["single_domain_themes"][:12]:
            lines.append("• " + item["label"] + " — " + ", ".join(item["domains"]))
    lines.append("Domain evidence trail:")
    for domain, details in integrated["domains"].items():
        lines.append("• " + domain + ": " + ("; ".join(details["evidence"]) if details["evidence"] else "no usable input"))
    lines.append("Interpretation limits:")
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


# Expanded numerology remedy layer. The only planet-number mapping used here
# is the explicitly labelled Indian Ank Jyotish correspondence.
_legacy_cross_system_remedies = build_cross_system_remedies

def build_cross_system_remedies(numerology, palm_inputs, astrology_remedies):
    from core.native_numerology import numerology_remedy_guidance
    rows = _legacy_cross_system_remedies(numerology, palm_inputs, astrology_remedies)
    guidance = numerology_remedy_guidance(numerology)
    for row in rows:
        row["numerology_remedy_basis"] = [
            item for item in guidance["indian_ank_jyotish"]
            if item["planet"] == row.get("planet")
        ]
    return rows


# Complete the Indian Ank Jyotish nine-number correspondence used by the remedy annotator.
NUMBER_LORDS = {1: 'Sun', 2: 'Moon', 3: 'Jupiter', 4: 'Rahu', 5: 'Mercury', 6: 'Venus', 7: 'Ketu', 8: 'Saturn', 9: 'Mars'}

# Final policy override: only the Indian Ank Jyotish birth-number layer may
# produce a number–graha remedy association. Other numerology traditions remain
# separate and are not silently mapped onto Vedic planetary remedies.
def build_cross_system_remedies(numerology, palm_inputs, astrology_remedies):
    from core.native_numerology import numerology_remedy_guidance
    guidance = numerology_remedy_guidance(numerology)
    associated = {item["planet"] for item in guidance["indian_ank_jyotish"]}
    output = []
    for item in astrology_remedies or []:
        row = dict(item)
        planet = row.get("planet")
        row["numerology_association"] = planet in associated
        row["numerology_remedy_basis"] = [
            detail for detail in guidance["indian_ank_jyotish"]
            if detail["planet"] == planet
        ]
        row["basis"] = (
            "Indian Ank Jyotish Moolank/Bhagyank association; optional traditional context."
            if planet in associated else
            "Astrology candidate only; no supported Indian Ank Jyotish number association."
        )
        output.append(row)
    output.sort(key=lambda item: (not item["numerology_association"], item.get("planet", "")))
    return output[:3]
