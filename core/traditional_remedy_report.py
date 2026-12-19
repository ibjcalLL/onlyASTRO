"""Focused traditional Yantra and Mantra guidance from chart strength indicators.

The report is descriptive and devotional guidance, not a guaranteed outcome or
medical, financial, legal, or other professional advice.
"""
from core.astro_engine import MANTRAS, YANTRAS

LABELS = {
    "en": {
        "title": "TRADITIONAL REMEDIES & GUIDANCE",
        "strong": "STRONG POINTS — maintain and cultivate",
        "weak": "WEAK POINTS — areas for mindful effort",
        "problem": "PROBLEM POINTS — areas needing extra care",
        "no_data": "No points in this category were identified by the current simplified chart scoring.",
        "yantra": "Yantra",
        "mantra": "Mantra",
        "basis": "Basis",
        "strong_basis": "Supportive placement (score ≥ 2); use as a reflective devotional focus.",
        "weak_basis": "Placement needing attention (score ≤ -1); traditional symbolism only.",
        "problem_basis": "Challenging placement in house 6, 8 or 12; traditional symbolism only.",
        "note": "These are optional traditional practices, not proven treatments or guarantees. Choose practices in keeping with your beliefs; no gemstone, purchase, fasting, or costly ritual is required.",
    },
    "bn": {
        "title": "ঐতিহ্যগত প্রতিকার ও নির্দেশনা",
        "strong": "শক্তিশালী দিক — বজায় রাখুন ও বিকশিত করুন",
        "weak": "দুর্বল দিক — সচেতন প্রচেষ্টার ক্ষেত্র",
        "problem": "সমস্যার দিক — অতিরিক্ত যত্নের ক্ষেত্র",
        "no_data": "বর্তমান সরলীকৃত চার্ট স্কোরিংয়ে এই বিভাগে কোনো দিক চিহ্নিত হয়নি।",
        "yantra": "যন্ত্র",
        "mantra": "মন্ত্র",
        "basis": "ভিত্তি",
        "strong_basis": "সহায়ক অবস্থান (স্কোর ≥ ২); মননশীল ভক্তিমূলক স্মারক হিসেবে ব্যবহার করুন।",
        "weak_basis": "মনোযোগের প্রয়োজন এমন অবস্থান (স্কোর ≤ -১); শুধুমাত্র ঐতিহ্যগত প্রতীকী ব্যাখ্যা।",
        "problem_basis": "৬, ৮ বা ১২ নম্বর ভাবে চ্যালেঞ্জসূচক অবস্থান; শুধুমাত্র ঐতিহ্যগত প্রতীকী ব্যাখ্যা।",
        "note": "এগুলি ঐচ্ছিক ঐতিহ্যগত অনুশীলন; প্রমাণিত চিকিৎসা বা নিশ্চয়তা নয়। বিশ্বাস অনুযায়ী অনুশীলন বেছে নিন; কোনো রত্ন, কেনাকাটা, উপবাস বা ব্যয়বহুল আচার আবশ্যক নয়।",
    },
    "hi": {
        "title": "पारंपरिक उपाय एवं मार्गदर्शन",
        "strong": "मजबूत पक्ष — बनाए रखें और विकसित करें",
        "weak": "कमज़ोर पक्ष — सजग प्रयास के क्षेत्र",
        "problem": "समस्या के पक्ष — अतिरिक्त सावधानी के क्षेत्र",
        "no_data": "वर्तमान सरल चार्ट स्कोरिंग में इस श्रेणी का कोई बिंदु नहीं मिला।",
        "yantra": "यंत्र",
        "mantra": "मंत्र",
        "basis": "आधार",
        "strong_basis": "सहायक स्थिति (स्कोर ≥ २); चिंतनशील भक्ति-स्मरण के रूप में अपनाएँ।",
        "weak_basis": "ध्यान देने योग्य स्थिति (स्कोर ≤ -१); केवल पारंपरिक प्रतीकात्मक अर्थ।",
        "problem_basis": "भाव ६, ८ या १२ में चुनौतीपूर्ण स्थिति; केवल पारंपरिक प्रतीकात्मक अर्थ।",
        "note": "ये वैकल्पिक पारंपरिक अभ्यास हैं, प्रमाणित उपचार या गारंटी नहीं। अपनी आस्था के अनुसार चुनें; रत्न, खरीदारी, उपवास या महँगा अनुष्ठान आवश्यक नहीं है।",
    },
}


def build_traditional_remedy_report(chart, lang="en"):
    """Show only curated Yantra/Mantra entries linked to strong, weak and problem rows."""
    code = lang if lang in LABELS else "en"
    labels = LABELS[code]
    rows = (chart or {}).get("strength_rows", []) or []
    groups = (
        ("strong", [r for r in rows if r.get("score", 0) >= 2],
         labels["strong_basis"]),
        ("weak", [r for r in rows if r.get("score", 0) <= -1],
         labels["weak_basis"]),
        ("problem", [r for r in rows if r.get("score", 0) <= -1 and r.get("house") in (6, 8, 12)],
         labels["problem_basis"]),
    )
    lines = ["[b][color=F4D27A]" + labels["title"] + "[/color][/b]"]
    for key, selected, basis in groups:
        lines.extend(["", "[b]" + labels[key] + "[/b]"])
        if not selected:
            lines.append("• " + labels["no_data"])
            continue
        seen = set()
        for row in selected:
            planet = row.get("planet")
            if planet in seen or planet not in YANTRAS or planet not in MANTRAS:
                continue
            seen.add(planet)
            mantra = MANTRAS[planet]
            lines.extend([
                "• " + str(planet) + " — " + labels["basis"] + ": " + basis,
                "  " + labels["yantra"] + ": " + YANTRAS[planet],
                "  " + labels["mantra"] + " (Sanskrit): " + str(mantra[0]),
                "  " + labels["mantra"] + " (Bengali): " + str(mantra[1]),
                "  " + labels["mantra"] + " (Roman): " + str(mantra[2]),
                "  " + labels["mantra"] + " (Hindi): " + str(mantra[3]),
            ])
        if not seen:
            lines.append("• " + labels["no_data"])
    lines.extend(["", labels["note"]])
    return "\n".join(lines)
