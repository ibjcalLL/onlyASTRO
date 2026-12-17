"""Conservative three-system synthesis for JyotiSangam reports.

The module reports only evidence actually supplied/calculated. It never invents
palm observations or treats traditional systems as scientifically validated.
"""
from datetime import date

from core.comparative_readings import calculate_numerology, compare_palms, palm_input_status


LABELS = {
    "en": {
        "title": "UNIFIED THREE-SYSTEM ASSESSMENT",
        "strong": "COMBINED STRONG POINTS",
        "weak": "COMBINED WEAK POINTS",
        "problems": "PROBLEM AREAS TO WATCH",
        "agreement": "THREE-SYSTEM AGREEMENT",
        "numerology": "NUMEROLOGY: SIX METHODS",
        "palm": "PALMISTRY: LEFT + RIGHT HANDS",
        "remedies": "TRADITIONAL YANTRA & MANTRA REMEDIES",
        "note": "Interpretive guidance only; not a scientific prediction, diagnosis, or guarantee.",
        "pending": "Palmistry is pending: no left- or right-hand observations were supplied. No palm result has been inferred.",
        "partial": "This is a partial synthesis of the available astrology and numerology inputs, not a completed three-system conclusion.",
        "no_strong": "No clear supportive placement was flagged by this simplified astrology model.",
        "no_weak": "No clear challenging placement was flagged by this simplified astrology model.",
        "same_number": "The Pythagorean life-path and Indian bhagyank use the same birth-date digit-sum input; do not count them as independent confirmation.",
        "different_number": "The birth-date methods produce different core numbers; this is a difference between methods, not a contradiction about a factual outcome.",
        "name_unavailable": "Name-based numerology is unavailable because the supplied name has no Latin letters. A reviewed native-script transliteration is not yet implemented.",
        "palm_ready": "Both hands have observations; the six palmistry lenses are listed below. Their traditional interpretations remain descriptive, not predictive.",
    },
    "bn": {
        "title": "তিন পদ্ধতির সমন্বিত মূল্যায়ন",
        "strong": "সমন্বিত শক্তিশালী দিক",
        "weak": "সমন্বিত দুর্বল দিক",
        "problems": "যে সমস্যার ক্ষেত্রে সতর্ক থাকবেন",
        "agreement": "তিন পদ্ধতির সামঞ্জস্য",
        "numerology": "সংখ্যাতত্ত্ব: ছয়টি পদ্ধতি",
        "palm": "হস্তরেখা: বাম ও ডান হাত",
        "remedies": "ঐতিহ্যগত যন্ত্র ও মন্ত্রের প্রতিকার",
        "note": "এগুলি ঐতিহ্যভিত্তিক ব্যাখ্যা; বৈজ্ঞানিক ভবিষ্যদ্বাণী, রোগনির্ণয় বা নিশ্চয়তা নয়।",
        "pending": "হস্তরেখা বিশ্লেষণ অপেক্ষমাণ: বাম বা ডান হাতের পর্যবেক্ষণ দেওয়া হয়নি। কোনো ফল অনুমান করা হয়নি।",
        "partial": "এটি উপলব্ধ জ্যোতিষ ও সংখ্যাতত্ত্বের আংশিক সমন্বয়; তিন পদ্ধতির পূর্ণ সিদ্ধান্ত নয়।",
        "no_strong": "এই সরল জ্যোতিষ মডেলে স্পষ্ট সহায়ক অবস্থান চিহ্নিত হয়নি।",
        "no_weak": "এই সরল জ্যোতিষ মডেলে স্পষ্ট চ্যালেঞ্জিং অবস্থান চিহ্নিত হয়নি।",
        "same_number": "পাইথাগোরীয় লাইফ-পাথ ও ভারতীয় ভাগ্যাঙ্ক একই জন্মতারিখের অঙ্ক-যোগ ব্যবহার করে; এগুলিকে স্বাধীন প্রমাণ হিসেবে গণ্য করবেন না।",
        "different_number": "জন্মতারিখ-ভিত্তিক পদ্ধতিগুলিতে ভিন্ন মূল সংখ্যা এসেছে; এটি পদ্ধতিগত পার্থক্য, বাস্তব ফলের বিরোধ নয়।",
        "name_unavailable": "প্রদত্ত নামে লাতিন অক্ষর নেই বলে নাম-ভিত্তিক গণনা করা যায়নি। যাচাইকৃত বাংলা/দেবনাগরী রূপান্তর এখনও যুক্ত হয়নি।",
        "palm_ready": "দুই হাতের পর্যবেক্ষণ দেওয়া হয়েছে; নিচে ছয়টি হস্তরেখা-পদ্ধতি দেখানো হয়েছে। ব্যাখ্যাগুলি বর্ণনামূলক, ভবিষ্যদ্বাণীমূলক নয়।",
    },
    "hi": {
        "title": "तीनों प्रणालियों का संयुक्त आकलन",
        "strong": "संयुक्त मजबूत पक्ष",
        "weak": "संयुक्त कमजोर पक्ष",
        "problems": "ध्यान देने योग्य समस्या क्षेत्र",
        "agreement": "तीनों प्रणालियों में समानता",
        "numerology": "अंक ज्योतिष: छह पद्धतियाँ",
        "palm": "हस्तरेखा: बायाँ + दायाँ हाथ",
        "remedies": "पारंपरिक यंत्र और मंत्र उपाय",
        "note": "ये पारंपरिक व्याख्याएँ हैं; वैज्ञानिक भविष्यवाणी, निदान या गारंटी नहीं।",
        "pending": "हस्तरेखा विश्लेषण लंबित है: बाएँ या दाएँ हाथ का कोई अवलोकन नहीं दिया गया। कोई निष्कर्ष गढ़ा नहीं गया।",
        "partial": "यह उपलब्ध ज्योतिष और अंक-ज्योतिष इनपुट का आंशिक संयोजन है, तीनों प्रणालियों का पूर्ण निष्कर्ष नहीं।",
        "no_strong": "इस सरल ज्योतिष मॉडल में कोई स्पष्ट सहायक स्थिति नहीं मिली।",
        "no_weak": "इस सरल ज्योतिष मॉडल में कोई स्पष्ट चुनौतीपूर्ण स्थिति नहीं मिली।",
        "same_number": "पाइथागोरियन लाइफ-पाथ और भारतीय भाग्यांक एक ही जन्म-तिथि अंक-योग का उपयोग करते हैं; इन्हें स्वतंत्र पुष्टि न मानें।",
        "different_number": "जन्म-तिथि आधारित पद्धतियों में अलग मूल अंक मिले; यह पद्धतियों का अंतर है, किसी वास्तविक परिणाम का विरोध नहीं।",
        "name_unavailable": "दिए गए नाम में लैटिन अक्षर नहीं हैं, इसलिए नाम-आधारित गणना उपलब्ध नहीं है। सत्यापित देवनागरी/भारतीय लिपि रूपांतरण अभी लागू नहीं है।",
        "palm_ready": "दोनों हाथों के अवलोकन दिए गए हैं; नीचे छह हस्तरेखा दृष्टिकोण सूचीबद्ध हैं। व्याख्याएँ वर्णनात्मक हैं, भविष्यवाणी नहीं।",
    },
}

PALM_LENSES = (
    "Hasta Samudrika (Indian tradition)", "Chinese Shou Xiang",
    "Western Cheiromancy", "Cheiro-style hand reading",
    "Benham-style hand analysis", "Modern descriptive hand morphology",
)


def build_unified_section(chart, numerology, palms, remedy_list, lang="en"):
    """Build a localized, evidence-labelled summary; palm inputs may be absent."""
    lang = lang if lang in LABELS else "en"
    t = LABELS[lang]
    lines = [f"[b]{t['title']}[/b]", "",
             f"[b]{t['strong']}[/b]"]
    strengths = [r for r in chart.get("strength_rows", []) if r.get("score", 0) >= 2]
    if strengths:
        lines.extend(f"• Astrology: {r['planet']} in {r['sign']} (house {r['house']}) is supportive in this simplified model."
                     for r in strengths[:3])
    else:
        lines.append("• " + t["no_strong"])

    birth_values = []
    if numerology:
        p = numerology.get("Pythagorean", {})
        i = numerology.get("Indian Ank Jyotish (birth-number layer)", {})
        if "life_path" in p:
            birth_values.append(p["life_path"])
        if "bhagyank" in i:
            birth_values.append(i["bhagyank"])
        if birth_values and len(set(birth_values)) == 1:
            lines.append("• Numerology: " + t["same_number"])
    lines.extend(["", f"[b]{t['weak']}[/b]"])
    weaknesses = [r for r in chart.get("strength_rows", []) if r.get("score", 0) <= -1]
    if weaknesses:
        lines.extend(f"• Astrology: {r['planet']} in {r['sign']} (house {r['house']}) may merit reflection; this is not a prediction."
                     for r in weaknesses[:3])
    else:
        lines.append("• " + t["no_weak"])

    lines.extend(["", f"[b]{t['problems']}[/b]"])
    problem_rows = [r for r in weaknesses if r.get("house") in (6, 8, 12)]
    if problem_rows:
        for r in problem_rows[:3]:
            themes = {6: "routines, service and manageable challenges",
                      8: "change, uncertainty and shared resources",
                      12: "rest, expenses and personal boundaries"}
            lines.append(f"• House {r['house']} / {r['planet']}: reflect on {themes[r['house']]} (traditional symbolism only).")
    else:
        lines.append("• No specific problem area is established by the available simplified indicators.")

    lines.extend(["", f"[b]{t['agreement']}[/b]"])
    status = palm_input_status(
        palms.get("left", {}) if palms else {},
        palms.get("right", {}) if palms else {},
    )
    if status["ready"]:
        lines.append("• " + t["palm_ready"])
    else:
        lines.append("• " + t["partial"])
        lines.append("• " + t["pending"])
    if birth_values and len(set(birth_values)) == 1:
        lines.append("• " + t["same_number"])
    if numerology is None:
        lines.append("• " + t["name_unavailable"])

    lines.extend(["", f"[b]{t['numerology']}[/b]"])
    if numerology:
        for method, values in numerology.items():
            visible = []
            for key, value in values.items():
                if key == "method":
                    continue
                if isinstance(value, dict):
                    value = ", ".join(f"{k}:{v}" for k, v in value.items())
                elif isinstance(value, list):
                    value = ", ".join(map(str, value))
                visible.append(f"{key.replace('_', ' ')}={value}")
            lines.append(f"• {method}: " + ("; ".join(visible) if visible else "not available"))
    else:
        lines.append("• " + t["name_unavailable"])

    lines.extend(["", f"[b]{t['palm']}[/b]"])
    for lens in PALM_LENSES:
        lines.append("• " + lens + ": " + ("bilateral observations supplied; interpretive catalogue is limited" if status["ready"] else "awaiting hand observations"))
    if status["left_provided"] or status["right_provided"]:
        for hand_name, hand_key in (("Left hand", "left"), ("Right hand", "right")):
            hand_data = (palms or {}).get(hand_key, {})
            observed = [f"{key.replace('_', ' ')}: {value}" for key, value in hand_data.items()
                        if value not in ("not_observed", "unclear", None, [], "")]
            lines.append("• " + hand_name + ": " + ("; ".join(observed) if observed else "skipped / not observed"))
    lines.extend(["", f"[b]{t['remedies']}[/b]", "• Remedy selection currently follows the simplified astrology indicators; numerology- and palmistry-specific remedy matching is not yet implemented."])
    if remedy_list:
        for item in remedy_list:
            mantra = item.get("mantra", ("", "", "", ""))
            lines.append(f"• {item.get('planet', 'Traditional focus')}: {item.get('yantra', '')}")
            if mantra:
                lines.append("  Sanskrit: " + str(mantra[0]))
                lines.append("  Bengali: " + str(mantra[1]))
                lines.append("  Roman: " + str(mantra[2]))
                lines.append("  Meaning: " + str(mantra[3]))
    else:
        lines.append("• No remedy was selected by the available calculation.")
    lines.extend(["", t["note"]])
    return "\n".join(lines)


def calculate_report_inputs(name, birth_date, left_palm=None, right_palm=None):
    """Return numerology and validated bilateral palm data without fabricating inputs."""
    try:
        numerology = calculate_numerology(name, date.fromisoformat(birth_date))
    except (ValueError, TypeError):
        numerology = None
    palms = compare_palms(left_palm or {}, right_palm or {})
    return numerology, {"left": left_palm or {}, "right": right_palm or {}}
