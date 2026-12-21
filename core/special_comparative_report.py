"""Unified comparative report tables and evidence-labelled synthesis."""
from core.integrated_engine import build_integrated_comparison

HEADINGS = {
    "en": {
        "title": "UNIFIED SPECIAL COMPARATIVE RESULT & PREDICTION",
        "complete_integration": "COMPLETE THREE-TRADITION INTEGRATION",
        "coverage_snapshot": "REPORT EVIDENCE COVERAGE AT A GLANCE", "available": "available", "missing": "missing", "domain_names": {"Astronomy": "Astronomy", "Astrology": "Astrology", "Numerology": "Numerology", "Palmistry": "Palmistry"},
        "astronomy_evidence": "ASTRONOMY — MEASURED POSITION EVIDENCE",
        "astronomy_backend": "Astronomy calculation backend",
        "astro": "1. ASTROLOGY — METHOD-BY-METHOD COMPARISON",
        "astro_synthesis": "INTEGRATED ASTROLOGY SYNTHESIS",
        "num": "2. NUMEROLOGY — METHOD-BY-METHOD COMPARISON",
        "num_synthesis": "INTEGRATED NUMEROLOGY SYNTHESIS",
        "palm": "3. PALMISTRY — METHOD-BY-METHOD COMPARISON",
        "palm_synthesis": "INTEGRATED PALMISTRY SYNTHESIS",
        "combined": "4. ASTROLOGY + NUMEROLOGY + PALMISTRY — COMBINED COMPARISON",
        "combined_synthesis": "FOUR-DOMAIN INTEGRATION — MEASURED ASTRONOMY + THREE INTERPRETIVE TRADITIONS",
        "remedy": "5. PERSONALIZED TRADITIONAL YANTRA & MANTRA GUIDANCE",
        "method": "Method", "result": "Calculated result / evidence", "reading": "Comparative interpretation",
        "note": "Interpretive note", "no_data": "No usable input is available.",
        "shared": "Themes echoed by at least two distinct traditions",
        "distinct": "Themes appearing in one tradition only",
        "coverage": "Evidence coverage", "limitations": "Important limitations",
        "mantra_sanskrit": "Sanskrit", "mantra_bengali": "Bengali",
        "mantra_roman": "English Roman transliteration", "mantra_hindi": "Hindi Script (Devanagari)",
        "caution": "This is a traditional, reflective framework—not a scientifically validated prediction, probability, diagnosis, or guarantee. Methods within one tradition are not independent confirmations. Palmistry uses manual observations only; palm photographs are not automatically interpreted.",
        "astro_summary": "Astrology methods are compared below. The synthesis gives greater weight to recurring chart themes while retaining method-specific differences and the model's calculation limits.",
        "num_summary": "Numerology values are shown side by side without labelling numbers as objectively good or bad. Repeated use of the same birth-date digits is not independent confirmation.",
        "palm_summary": "Palmistry lenses are descriptive interpretations of the same user-entered left/right hand observations; they are not six independent measurements or photo-derived findings.",
        "combined_summary": "The combined view reports four evidence domains. Astronomy contributes measured coordinate evidence; Astrology, Numerology and Palmistry contribute interpretive themes. A theme is counted once per interpretive tradition, not once per technique. Shared themes are symbolic agreement, not independent scientific confirmation.",
        "yantra": "Yantra", "planet": "Planetary focus", "mantra": "Mantra recitation order",
        "no_remedies": "No remedy candidate was returned by the current calculation.",
        "same_observations": "Uses the same bilateral observations; each named tradition is a separate interpretive lens, not an independent calculation.",
        "strength_points": "Strengths identified in the combined reading",
        "weak_points": "Weak points requiring attention",
        "problem_points": "Potential problem areas",
        "remedy_basis": "Why this remedy was selected",
        "yantra_process": "Traditional Yantra practice",
        "chanting_process": "Mantra chanting method",
        "practice_caution": "Practice is optional and devotional; it is not a guaranteed result or a substitute for practical, medical, legal or financial help.",
        "agreement_strength": "Cross-tradition agreement strength (descriptive only)",
        "tensions": "Themes that may pull in different directions",
        "timing_scope": "Time-horizon discipline",
        "baseline_scope": "Baseline reflection",
        "current_scope": "Current period",
        "future_scope": "Future period",

    },
    "bn": {
        "title": "সমন্বিত বিশেষ তুলনামূলক ফলাফল ও পূর্বাভাস",
        "coverage_snapshot": "প্রতিবেদনের প্রমাণের পরিধি এক নজরে", "available": "উপলব্ধ", "missing": "অনুপস্থিত", "domain_names": {"Astronomy": "জ্যোতির্বিজ্ঞান", "Astrology": "জ্যোতিষ", "Numerology": "সংখ্যাতত্ত্ব", "Palmistry": "হস্তরেখা"},
        "complete_integration": "তিনটি ঐতিহ্যের সম্পূর্ণ সমন্বিত বিশ্লেষণ",
        "astronomy_evidence": "জ্যোতির্বিজ্ঞান — পরিমাপকৃত গ্রহীয় অবস্থানের তথ্য",
        "astronomy_backend": "জ্যোতির্বিজ্ঞান গণনার ব্যাকএন্ড",
        "astro": "১. জ্যোতিষ — পদ্ধতিভিত্তিক তুলনা",
        "astro_synthesis": "সমন্বিত জ্যোতিষ বিশ্লেষণ",
        "num": "২. সংখ্যাতত্ত্ব — পদ্ধতিভিত্তিক তুলনা",
        "num_synthesis": "সমন্বিত সংখ্যাতাত্ত্বিক বিশ্লেষণ",
        "palm": "৩. হস্তরেখা — পদ্ধতিভিত্তিক তুলনা",
        "palm_synthesis": "সমন্বিত হস্তরেখা বিশ্লেষণ",
        "combined": "৪. জ্যোতিষ + সংখ্যাতত্ত্ব + হস্তরেখা — সম্মিলিত তুলনা",
        "combined_synthesis": "চার ক্ষেত্রের সমন্বয় — পরিমাপকৃত জ্যোতির্বিজ্ঞান ও তিনটি ব্যাখ্যামূলক ঐতিহ্য",
        "remedy": "৫. ঐতিহ্যগত যন্ত্র ও মন্ত্রের নির্দেশনা",
        "method": "পদ্ধতি", "result": "গণনার ফল / প্রমাণ", "reading": "তুলনামূলক ব্যাখ্যা",
        "note": "ব্যাখ্যামূলক মন্তব্য", "no_data": "ব্যবহারযোগ্য তথ্য নেই।",
        "shared": "অন্তত দুটি পৃথক ঐতিহ্যে প্রতিফলিত বিষয়",
        "distinct": "শুধু একটি ঐতিহ্যে দেখা বিষয়",
        "coverage": "তথ্যের পরিধি", "limitations": "গুরুত্বপূর্ণ সীমাবদ্ধতা",
        "mantra_sanskrit": "সংস্কৃত", "mantra_bengali": "বাংলা",
        "mantra_roman": "ইংরেজি রোমান উচ্চারণ", "mantra_hindi": "হিন্দি লিপি (দেবনাগরী)",
        "caution": "এটি ঐতিহ্যভিত্তিক চিন্তামূলক কাঠামো—বৈজ্ঞানিকভাবে যাচাইকৃত ভবিষ্যদ্বাণী, সম্ভাবনা, রোগনির্ণয় বা নিশ্চয়তা নয়। একই ঐতিহ্যের একাধিক পদ্ধতি স্বাধীন প্রমাণ নয়। হস্তরেখা কেবল হাতে-লেখা পর্যবেক্ষণ ব্যবহার করে; ছবির স্বয়ংক্রিয় বিশ্লেষণ হয় না।",
        "astro_summary": "নিচে জ্যোতিষের পদ্ধতিগুলি পাশাপাশি তুলনা করা হয়েছে। সমন্বিত ব্যাখ্যায় পুনরাবৃত্ত বিষয়গুলিকে গুরুত্ব দেওয়া হয়েছে, পাশাপাশি পদ্ধতিগত পার্থক্য ও গণনার সীমাবদ্ধতা বজায় রাখা হয়েছে।",
        "num_summary": "সংখ্যাগুলি পাশাপাশি দেখানো হয়েছে; কোনো সংখ্যাকে বস্তুনিষ্ঠভাবে ভালো বা খারাপ বলা হয়নি। একই জন্মতারিখের অঙ্ক পুনর্ব্যবহার স্বাধীন নিশ্চিতকরণ নয়।",
        "palm_summary": "হস্তরেখার বিভিন্ন দৃষ্টিভঙ্গি ব্যবহারকারীর দেওয়া একই বাম/ডান হাতের পর্যবেক্ষণের ব্যাখ্যা; এগুলি ছয়টি স্বাধীন পরিমাপ বা ছবিভিত্তিক ফল নয়।",
        "combined_summary": "সমন্বিত প্রতিবেদনে চারটি প্রমাণক্ষেত্র দেখানো হয়। জ্যোতির্বিজ্ঞান পরিমাপকৃত স্থানাঙ্কের তথ্য দেয়; জ্যোতিষ, সংখ্যাতত্ত্ব ও হস্তরেখা ব্যাখ্যামূলক বিষয় দেয়। প্রতিটি ব্যাখ্যামূলক ঐতিহ্যের বিষয় একবার গণনা করা হয়, প্রতিটি কৌশল আলাদা ভোট নয়। মিল প্রতীকী সামঞ্জস্য, বৈজ্ঞানিক নিশ্চিতকরণ নয়।",
        "yantra": "যন্ত্র", "planet": "গ্রহ-সংক্রান্ত নির্দেশ", "mantra": "মন্ত্র পাঠের ক্রম",
        "no_remedies": "বর্তমান গণনা থেকে কোনো প্রতিকারের প্রস্তাব পাওয়া যায়নি।",
        "same_observations": "একই দুই হাতের পর্যবেক্ষণ ব্যবহৃত হয়েছে; প্রতিটি ঐতিহ্য আলাদা ব্যাখ্যার দৃষ্টিভঙ্গি, স্বাধীন গণনা নয়।",
        "strength_points": "সমন্বিত পাঠে চিহ্নিত শক্তির দিক",
        "weak_points": "যে দুর্বল দিকগুলিতে মনোযোগ প্রয়োজন",
        "problem_points": "সম্ভাব্য সমস্যার ক্ষেত্র",
        "remedy_basis": "এই প্রতিকার নির্বাচনের কারণ",
        "yantra_process": "প্রচলিত যন্ত্র ব্যবহারের পদ্ধতি",
        "chanting_process": "মন্ত্র জপের পদ্ধতি",
        "practice_caution": "এই অনুশীলন ঐচ্ছিক ও ভক্তিমূলক; এটি নিশ্চিত ফলের প্রতিশ্রুতি নয় এবং বাস্তব, চিকিৎসা, আইনি বা আর্থিক সহায়তার বিকল্প নয়।",
        "agreement_strength": "ঐতিহ্যগুলির মধ্যে মিলের মাত্রা (শুধু বর্ণনামূলক)",
        "tensions": "যে বিষয়গুলি ভিন্ন দিকে টানতে পারে",
        "timing_scope": "সময়ভিত্তিক ব্যাখ্যার সীমা",
        "baseline_scope": "মৌলিক/জীবনভিত্তিক প্রতিফলন",
        "current_scope": "বর্তমান সময়কাল",
        "future_scope": "ভবিষ্যৎ সময়কাল",

    },
    "hi": {
        "title": "एकीकृत विशेष तुलनात्मक परिणाम और भविष्य-दृष्टि",
        "coverage_snapshot": "रिपोर्ट साक्ष्य कवरेज एक नज़र में", "available": "उपलब्ध", "missing": "अनुपलब्ध", "domain_names": {"Astronomy": "खगोल विज्ञान", "Astrology": "ज्योतिष", "Numerology": "अंक ज्योतिष", "Palmistry": "हस्तरेखा"},
        "complete_integration": "तीनों परंपराओं का संपूर्ण एकीकृत विश्लेषण",
        "astronomy_evidence": "खगोल विज्ञान — मापे गए ग्रहों की स्थिति का साक्ष्य",
        "astronomy_backend": "खगोल गणना बैकएंड",
        "astro": "१. ज्योतिष — पद्धति-वार तुलना",
        "astro_synthesis": "एकीकृत ज्योतिषीय संश्लेषण",
        "num": "२. अंक ज्योतिष — पद्धति-वार तुलना",
        "num_synthesis": "एकीकृत अंक-ज्योतिषीय संश्लेषण",
        "palm": "३. हस्तरेखा — पद्धति-वार तुलना",
        "palm_synthesis": "एकीकृत हस्तरेखा संश्लेषण",
        "combined": "४. ज्योतिष + अंक ज्योतिष + हस्तरेखा — संयुक्त तुलना",
        "combined_synthesis": "चार क्षेत्रों का एकीकरण — मापा गया खगोल विज्ञान और तीन व्याख्यात्मक परंपराएँ",
        "remedy": "५. पारंपरिक यंत्र और मंत्र मार्गदर्शन",
        "method": "पद्धति", "result": "गणना परिणाम / साक्ष्य", "reading": "तुलनात्मक व्याख्या",
        "note": "व्याख्यात्मक टिप्पणी", "no_data": "उपयोगी इनपुट उपलब्ध नहीं है।",
        "shared": "कम-से-कम दो अलग परंपराओं में दोहराए गए विषय",
        "distinct": "केवल एक परंपरा में दिखाई देने वाले विषय",
        "coverage": "साक्ष्य उपलब्धता", "limitations": "महत्वपूर्ण सीमाएँ",
        "mantra_sanskrit": "संस्कृत", "mantra_bengali": "बंगाली",
        "mantra_roman": "अंग्रेज़ी रोमन लिप्यंतरण", "mantra_hindi": "हिन्दी लिपि (देवनागरी)",
        "caution": "यह पारंपरिक चिंतन का ढाँचा है—वैज्ञानिक रूप से प्रमाणित भविष्यवाणी, संभावना, निदान या गारंटी नहीं। एक ही परंपरा की कई विधियाँ स्वतंत्र पुष्टि नहीं हैं। हस्तरेखा केवल मैन्युअल अवलोकनों पर आधारित है; फोटो का स्वचालित विश्लेषण नहीं होता।",
        "astro_summary": "नीचे ज्योतिषीय विधियों की साथ-साथ तुलना है। संश्लेषण में दोहराए गए संकेतों को महत्व दिया गया है, साथ ही पद्धतिगत अंतर और गणना की सीमाएँ भी रखी गई हैं।",
        "num_summary": "अंक साथ-साथ दिखाए गए हैं; किसी अंक को वस्तुनिष्ठ रूप से अच्छा या बुरा नहीं कहा गया। जन्म-तिथि के समान अंकों का दोबारा उपयोग स्वतंत्र पुष्टि नहीं है।",
        "palm_summary": "हस्तरेखा के विभिन्न दृष्टिकोण उपयोगकर्ता द्वारा दिए गए उन्हीं बाएँ/दाएँ हाथ के अवलोकनों की व्याख्या हैं; ये छह स्वतंत्र माप या फोटो-आधारित निष्कर्ष नहीं हैं।",
        "combined_summary": "संयुक्त रिपोर्ट में चार साक्ष्य क्षेत्र दिखाए जाते हैं। खगोल विज्ञान मापे गए निर्देशांक देता है; ज्योतिष, अंक ज्योतिष और हस्तरेखा व्याख्यात्मक विषय देते हैं। प्रत्येक व्याख्यात्मक परंपरा का विषय एक बार गिना जाता है, हर तकनीक अलग मत नहीं है। साझा विषय प्रतीकात्मक सामंजस्य हैं, वैज्ञानिक पुष्टि नहीं।",
        "yantra": "यंत्र", "planet": "ग्रह-संबंधी संकेत", "mantra": "मंत्र पाठ का क्रम",
        "no_remedies": "वर्तमान गणना से कोई उपाय उम्मीदवार नहीं मिला।",
        "same_observations": "वही दोनों हाथों के अवलोकन उपयोग किए गए हैं; प्रत्येक परंपरा अलग व्याख्यात्मक दृष्टिकोण है, स्वतंत्र गणना नहीं।",
        "strength_points": "एकीकृत पाठ में पहचाने गए मजबूत पक्ष",
        "weak_points": "ध्यान देने योग्य कमजोर पक्ष",
        "problem_points": "संभावित समस्या क्षेत्र",
        "remedy_basis": "यह उपाय चुनने का आधार",
        "yantra_process": "पारंपरिक यंत्र साधना की विधि",
        "chanting_process": "मंत्र जप की विधि",
        "practice_caution": "यह अभ्यास वैकल्पिक और भक्तिपरक है; यह निश्चित परिणाम की गारंटी नहीं है और व्यावहारिक, चिकित्सा, कानूनी या वित्तीय सहायता का विकल्प नहीं है।",
        "agreement_strength": "परंपराओं के बीच विषयगत सहमति (केवल वर्णनात्मक)",
        "tensions": "वे विषय जो अलग दिशाओं में खींच सकते हैं",
        "timing_scope": "समय-सीमा संबंधी सावधानी",
        "baseline_scope": "आधारभूत/जीवन-संबंधी चिंतन",
        "current_scope": "वर्तमान अवधि",
        "future_scope": "भविष्य की अवधि",

    },
}


def _clean(value):
    if value is None:
        return "—"
    if isinstance(value, float):
        import math
        if not math.isfinite(value):
            return "—"
    if isinstance(value, dict):
        return "; ".join(f"{k}: {_clean(v)}" for k, v in value.items())
    if isinstance(value, (list, tuple)):
        return ", ".join(_clean(v) for v in value)
    return str(value)


def _table(rows, labels, lang):
    """Render comparison rows as readable, narrow-screen table cards.

    The report is displayed by Kivy's text renderer rather than a Markdown
    engine, so pipe-delimited Markdown tables appeared as raw text. Each
    record is now a bordered, labelled table row that also wraps on phones.
    """
    import textwrap

    def cell_lines(label, value):
        prefix = str(label) + ": "
        available = 46 - len(prefix)
        wrapped = textwrap.wrap(
            _clean(value), width=max(16, available),
            break_long_words=True, break_on_hyphens=False,
        ) or ["—"]
        output = []
        for index, part in enumerate(wrapped):
            line = (prefix if index == 0 else " " * len(prefix)) + part
            output.append("│ " + line.ljust(50)[:50] + " │")
        return output

    if not rows:
        rows = [(labels["no_data"], "—", labels["no_data"])]
    lines = []
    for index, (method, result, note) in enumerate(rows, 1):
        if lines:
            lines.append("")
        lines.append("┌" + "─" * 52 + "┐")
        lines.append("│ " + ("COMPARISON " + str(index)).ljust(50) + " │")
        lines.extend(cell_lines(labels["method"], method))
        lines.extend(cell_lines(labels["result"], result))
        lines.extend(cell_lines(labels["note"], note))
        lines.append("└" + "─" * 52 + "┘")
    return "\n".join(lines)


def _astrology_rows(chart):
    chart = chart if isinstance(chart, dict) else {}
    systems = chart.get("systems", {})
    systems = systems if isinstance(systems, dict) else {}
    rows = []
    for method, data in systems.items():
        if method == "Numerology":
            continue
        if not isinstance(data, dict):
            rows.append((method, data, "Malformed method payload; omitted from interpretation."))
            continue
        details = {k: v for k, v in data.items() if k not in ("method", "note", "timeline")}
        note = data.get("note") or data.get("method") or "Calculated from the current chart model."
        rows.append((method, details or "Calculated; no additional detail returned", note))
    return rows


def _numerology_rows(numerology):
    rows = []
    for method, data in (numerology or {}).items():
        if isinstance(data, dict):
            details = {k: v for k, v in data.items() if k != "method"}
            note = data.get("method", "Tradition-specific calculation.")
        elif isinstance(data, (list, tuple)):
            details = {"Results": list(data)}
            note = "Tradition-specific calculation; values shown in native script."
        else:
            details = {"Result": data}
            note = "Tradition-specific calculation."
        rows.append((method, details, note))
    return rows


def _palm_rows(palms):
    from core.comparative_readings import compare_palms
    compared = compare_palms((palms or {}).get("left"), (palms or {}).get("right"))
    rows = []
    for method, data in compared.items():
        details = {
            "Left": {k: v for k, v in data.get("left", {}).items()
                     if v not in ("not_observed", "unclear", None, [], "")},
            "Right": {k: v for k, v in data.get("right", {}).items()
                      if v not in ("not_observed", "unclear", None, [], "")},
        }
        details = {k: v for k, v in details.items() if v}
        rows.append((method, details or "No clear features entered", data.get("note", HEADINGS["en"]["same_observations"])))
    return rows


def _integration_paragraphs(chart, numerology, palms, lang):
    labels = HEADINGS[lang]
    comparison = build_integrated_comparison(chart, numerology, palms)
    lines = [labels["combined_summary"], "", labels["coverage"] + ": " + comparison["coverage"]]
    shared = comparison["shared_themes"]
    unique = comparison["single_domain_themes"]
    lines.extend(["", labels["shared"] + ":"])
    if shared:
        lines.extend("• " + item["label"] + " — " + ", ".join(item["domains"])
                     for item in shared)
    else:
        lines.append("• " + labels["no_data"])
    lines.extend(["", labels["distinct"] + ":"])
    if unique:
        lines.extend("• " + item["label"] + " — " + ", ".join(item["domains"])
                     for item in unique[:16])
    else:
        lines.append("• " + labels["no_data"])
    lines.extend(["", labels["agreement_strength"] + ": " + comparison["agreement_strength"]])
    lines.extend(["", labels["tensions"] + ":"])
    if comparison["tensions"]:
        for item in comparison["tensions"]:
            lines.append("• " + " / ".join(item["labels"]) + " — " + item["note"])
    else:
        lines.append("• No mapped cross-theme tension was identified from the supplied observations.")
    temporal = comparison["temporal_scope"]
    lines.extend(["", labels["timing_scope"] + ":"])
    lines.append("• " + labels["baseline_scope"] + ": " + temporal["baseline"])
    lines.append("• " + labels["current_scope"] + ": " + temporal["current_period"])
    lines.append("• " + labels["future_scope"] + ": " + temporal["future_period"])
    lines.extend(["", labels["limitations"] + ":"])
    lines.extend("• " + item for item in comparison["limitations"])
    return "\n".join(lines)


def build_special_comparative_report(chart, numerology, palms, remedies, lang="en"):
    """Render comparison sections from shape-validated, available domain inputs."""
    chart = chart if isinstance(chart, dict) else {}
    numerology = numerology if isinstance(numerology, dict) else {}
    palms = palms if isinstance(palms, dict) else {}
    palms = {
        hand: value if isinstance(value, dict) else {}
        for hand, value in palms.items() if hand in ("left", "right")
    }
    remedies = [
        item for item in (remedies if isinstance(remedies, (list, tuple)) else [])
        if isinstance(item, dict)
    ]
    systems = chart.get("systems", {})
    if not isinstance(systems, dict):
        chart["systems"] = {}
    else:
        chart["systems"] = {
            name: payload if isinstance(payload, dict) else {}
            for name, payload in systems.items()
        }
    rows = chart.get("strength_rows", [])
    clean_rows = []
    if isinstance(rows, (list, tuple)):
        import math
        for row in rows:
            if not isinstance(row, dict):
                continue
            score = row.get("score", 0)
            if isinstance(score, bool) or not isinstance(score, (int, float)) or not math.isfinite(score):
                continue
            clean_rows.append(dict(row, score=score))
    chart["strength_rows"] = clean_rows
    code = lang if lang in ("en", "bn", "hi") else "en"
    labels = HEADINGS[code]
    comparison = build_integrated_comparison(chart, numerology, palms)
    sections = ["[b][color=F4D27A]" + labels["title"] + "[/color][/b]"]
    sections.extend(["", "[b]" + labels["coverage_snapshot"] + "[/b]"])
    for domain, evidence in comparison["domain_coverage"].items():
        domain_name = labels["domain_names"].get(domain, domain)
        state = labels["available"] if evidence["available"] else labels["missing"]
        sections.append("• " + domain_name + ": " + state + " (" + str(evidence["evidence_count"]) + " evidence items)")
    sections.append("• " + comparison["tradition_coverage"])

    sections.extend(["", "[b]" + labels["astro"] + "[/b]"])
    sections.append(_table(_astrology_rows(chart), labels, code) if chart else labels["no_data"])
    sections.extend(["", "[b]" + labels["astro_synthesis"] + "[/b]", labels["astro_summary"]])
    if chart:
        systems = chart.get("systems", {})
        vedic = systems.get("Vedic (Sidereal)", {})
        western = systems.get("Western (Tropical)", {})
        kp = systems.get("KP-inspired", {})
        sections.append("• Vedic sidereal: Ascendant " + _clean(vedic.get("ascendant")) +
                        "; Moon " + _clean(vedic.get("moon_sign")) +
                        "; Nakshatra " + _clean(vedic.get("nakshatra")) + ".")
        sections.append("• Western tropical: Sun " + _clean(western.get("sun_sign")) +
                        "; Moon " + _clean(western.get("moon_sign")) + ".")
        sections.append("• KP layer: star lord " + _clean(kp.get("nakshatra_lord")) +
                        "; sub-lord " + _clean(kp.get("sub_lord")) +
                        ". " + _clean(kp.get("note", "")))
        strengths = [r for r in chart.get("strength_rows", []) if r.get("score", 0) > 0]
        cautions = [r for r in chart.get("strength_rows", []) if r.get("score", 0) < 0]
        sections.append("• Supportive chart indicators: " + _clean(strengths[:4]))
        sections.append("• Indicators calling for attention: " + _clean(cautions[:4]))
        dasha_layer = systems.get("Vimshottari Dasha")
        dasha_layer = dasha_layer if isinstance(dasha_layer, dict) else {}
        dasha = dasha_layer.get("timeline")
        dasha = dasha if isinstance(dasha, dict) else {}
        for key, heading in (("active_mahadasha", "Current Vimshottari Mahadasha"),
                             ("active_antardasha", "Current Antardasha")):
            period = dasha.get(key)
            if not isinstance(period, dict):
                continue
            lord = period.get("lord")
            start = period.get("start_utc")
            end = period.get("end_utc")
            if all(isinstance(value, str) and value.strip() for value in (lord, start, end)):
                sections.append("• " + heading + ": " + lord + " (" + start[:10] + " — " + end[:10] + ").")

    sections.extend(["", "[b]" + labels["num"] + "[/b]"])
    sections.append(_table(_numerology_rows(numerology), labels, code) if numerology else labels["no_data"])
    sections.extend(["", "[b]" + labels["num_synthesis"] + "[/b]", labels["num_summary"]])
    if numerology:
        key_values = []
        for method, data in numerology.items():
            # Some traditions return native-script lists rather than keyed mappings.
            # Keep those visible in the table above without treating them as dicts here.
            if not isinstance(data, dict):
                continue
            vals = {k: v for k, v in data.items()
                    if k in ("life_path", "expression", "name_number", "soul_urge",
                             "personality", "birthday_number", "attitude_number",
                             "maturity_number", "moolank", "bhagyank", "personal_year")}
            if vals:
                sections.append("• " + method + ": " + _clean(vals))
                for key in ("life_path", "moolank", "bhagyank"):
                    if isinstance(data.get(key), int):
                        key_values.append((method, key, data[key]))
        if key_values:
            sections.append("• Core-number comparison: " + "; ".join(
                method + " " + key + "=" + str(value)
                for method, key, value in key_values
            ))
            sections.append("• Integration: where methods reuse the full birth-date digit sum, treat matching values as shared-input agreement rather than independent confirmation.")

    sections.extend(["", "[b]" + labels["palm"] + "[/b]"])
    palm_rows = _palm_rows(palms)
    sections.append(_table(palm_rows, labels, code) if palm_rows else labels["no_data"])
    sections.extend(["", "[b]" + labels["palm_synthesis"] + "[/b]", labels["palm_summary"]])
    from core.integrated_engine import PALM_THEME, THEME_LABELS
    hand_theme_sets = {}
    for hand in ("left", "right"):
        observed = {k: v for k, v in (palms or {}).get(hand, {}).items()
                    if v not in ("not_observed", "unclear", None, [], "")}
        sections.append("• " + hand.title() + " hand: " + _clean(observed or "No clear observations entered."))
        themes = set()
        for feature, value in observed.items():
            if feature == "mounts":
                continue
            themes.update(PALM_THEME.get(feature, {}).get(value, set()))
        hand_theme_sets[hand] = themes
    shared_palm = sorted(hand_theme_sets["left"] & hand_theme_sets["right"])
    distinct_palm = sorted(hand_theme_sets["left"] ^ hand_theme_sets["right"])
    sections.append("• Bilateral themes echoed by both hands: " + _clean(
        [THEME_LABELS.get(x, x.replace("_", " ")) for x in shared_palm] or "No shared mapped theme."
    ))
    sections.append("• Hand-specific themes to keep distinct: " + _clean(
        [THEME_LABELS.get(x, x.replace("_", " ")) for x in distinct_palm] or "No distinct mapped theme."
    ))
    sections.append("• These are traditional descriptive associations only; no line, health, lifespan or event inference is made from photographs.")

    sections.extend(["", "[b]" + labels["combined"] + "[/b]"])
    combined_rows = []
    for domain, data in comparison["domains"].items():
        combined_rows.append((domain, ", ".join(data["themes"]) or "No themes available",
                              "; ".join(data["evidence"]) or "No usable evidence"))
    sections.append(_table(combined_rows, labels, code))
    astronomy = comparison["domains"].get("Astronomy", {})
    positions = astronomy.get("positions", {})
    sections.extend(["", "[b]" + labels["astronomy_evidence"] + "[/b]"])
    if positions:
        metadata = chart.get("astronomy", {})
        metadata = metadata if isinstance(metadata, dict) else {}
        backend = metadata.get("backend") or metadata.get("provenance")
        if isinstance(backend, str) and backend.strip():
            sections.append("• " + labels["astronomy_backend"] + ": " + _clean(backend.strip()[:160]))
        for body, coordinates in sorted(positions.items()):
            longitude = coordinates.get("longitude_deg")
            latitude = coordinates.get("latitude_deg")
            sections.append(
                "• " + body + ": longitude " + f"{longitude:.6f}°"
                + "; latitude " + f"{latitude:.6f}°"
            )
        sections.append(
            "• These are coordinate outputs under the supplied calculation model; "
            "they are not interpreted here as independent symbolic predictions."
        )
    else:
        sections.append("• No measured planetary coordinate payload was supplied.")
    sections.extend(["", "[b]" + labels["combined_synthesis"] + "[/b]",
                      _integration_paragraphs(chart, numerology, palms, code)])

    sections.extend(["", "[b]" + labels["remedy"] + "[/b]"])
    if not remedies:
        sections.append(labels["no_remedies"])
    # Show the strengths and challenges that informed remedy selection.
    strengths = [r for r in (chart or {}).get("strength_rows", []) if r.get("score", 0) >= 2]
    challenges = [r for r in (chart or {}).get("strength_rows", []) if r.get("score", 0) <= -1]
    sections.extend(["", labels["strength_points"] + ":"])
    if strengths:
        sections.extend("• " + f'{r.get("planet")} in {r.get("sign")} (house {r.get("house")}, model score {r.get("score")}) — build on this through constructive habits.' for r in strengths[:5])
    else:
        sections.append("• " + labels["no_data"])
    sections.extend(["", labels["weak_points"] + ":"])
    if challenges:
        sections.extend("• " + f'{r.get("planet")} in {r.get("sign")} (house {r.get("house")}, model score {r.get("score")}) — treat as a reflection prompt, not a certain prediction.' for r in challenges[:5])
    else:
        sections.append("• No strongly challenging placement is flagged by the simplified chart model.")
    sections.extend(["", labels["problem_points"] + ":"])
    if challenges:
        for r in challenges[:5]:
            topic = {6: "routines, workload and manageable competition",
                     8: "change, uncertainty and shared responsibilities",
                     12: "rest, expenses and personal boundaries"}.get(r.get("house"), "patience and sustained effort")
            sections.append("• " + f'{r.get("planet")}-related themes may invite extra care around {topic}.')
    else:
        sections.append("• No dominant problem area is flagged by this simplified model.")
    for item in (remedies or [])[:3]:
        mantra = item.get("mantra", ("", "", "", ""))
        planet = item.get("planet")
        matching = next((r for r in challenges if r.get("planet") == planet), None)
        sections.extend([
            "",
            "• " + labels["planet"] + ": " + _clean(planet),
            "• " + labels["remedy_basis"] + ": " + (
                f'{planet} is among the lower-scoring placements in the simplified chart model (house {matching.get("house")}, score {matching.get("score")}).' if matching
                else "This is a traditional devotional association; no matching weak placement was identified."
            ),
            "• " + labels["yantra"] + ": " + _clean(item.get("yantra")),
            labels["yantra_process"] + ":",
            "1. Keep a correctly identified, respectfully sourced Yantra image or plate in a clean, quiet place; do not treat an artistic illustration as a ritually authenticated diagram.",
            "2. Sit calmly, offer a simple prayer if that is part of your tradition, and reflect on the constructive quality associated with the planet.",
            "3. Keep the practice simple and consistent; follow a qualified tradition-specific practitioner if you choose a formal consecration ritual.",
            labels["mantra"] + ":",
            labels["mantra_sanskrit"] + ": " + _clean(mantra[0] if len(mantra) > 0 else ""),
            labels["mantra_bengali"] + ": " + _clean(mantra[1] if len(mantra) > 1 else ""),
            labels["mantra_roman"] + ": " + _clean(mantra[2] if len(mantra) > 2 else ""),
            labels["mantra_hindi"] + ": " + _clean(mantra[3] if len(mantra) > 3 else ""),
            labels["chanting_process"] + ":",
            "1. Sit in a clean, quiet place and pronounce the mantra slowly and respectfully.",
            "2. If following a traditional count, use 11, 27 or 108 repetitions according to your capacity; a mala is optional.",
            "3. Keep attention on the meaning and the associated constructive habit; stop if the practice causes discomfort.",
        ])
    from core.domain_remedies import build_domain_remedy_guidance
    sections.extend(["", build_domain_remedy_guidance(numerology, palms, code)])
    sections.extend(["", labels["practice_caution"], "", labels["caution"]])
    return "\n".join(sections)
