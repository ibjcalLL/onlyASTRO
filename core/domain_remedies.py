"""Cautious Numerology and Palmistry guidance mappings.

Numerology devotional links use the app's declared Indian Ank Jyotish number-to-
graha correspondence and curated planetary mantra/yantra catalogue. This
correspondence is a modern practitioner convention, not a universal classical
rule; Rahu/Ketu mappings especially vary. Reference discussions:
https://udyogjyotish.com/en/numerology
https://iskconraichur.com/indian-numerology/

Palm observations are not assigned universal ritual remedies. They produce
practical reflection prompts only; no gemstone, health or event prescription.
"""
from core.astro_engine import MANTRAS, YANTRAS
from core.integrated_engine import NUMBER_LORDS, PALM_THEME, THEME_LABELS

NUMEROLOGY_KEYS = (
    # Only Indian Ank Jyotish Moolank/Bhagyank are mapped to Navagraha.
    # Pythagorean and Chaldean values remain within their own systems.
    ("Indian Ank Jyotish (birth-number layer)", "moolank"),
    ("Indian Ank Jyotish (birth-number layer)", "bhagyank"),
)

THEME_ACTIONS = {
    "leadership": "Set one clear weekly priority and review outcomes.",
    "initiative": "Break a meaningful goal into a small first action.",
    "communication": "Practise clear, respectful communication and verify important details.",
    "learning": "Follow a manageable study plan and seek qualified feedback.",
    "discipline": "Use a simple routine, realistic milestones and regular reviews.",
    "relationships": "Practise listening, boundaries, mutual respect and consent.",
    "harmony": "Make time for cooperation, creative activity and calm conflict resolution.",
    "courage": "Prepare for difficult tasks in small steps and seek support when needed.",
    "adaptability": "Adjust plans to changing circumstances without abandoning core values.",
    "reflection": "Keep a brief journal and revisit decisions after gathering facts.",
    "responsibility": "Choose one concrete responsibility and follow it through reliably.",
    "analysis": "Compare evidence, assumptions and alternatives before deciding.",
    "creativity": "Reserve regular time for creative practice and experimentation.",
    "practical_planning": "Translate intentions into a budget, calendar or checklist.",
    "patience": "Use staged goals; avoid forcing decisions before essential information is available.",
}

THEME_ACTIONS_BN = {
    "leadership": "সপ্তাহের একটি স্পষ্ট অগ্রাধিকার ঠিক করে ফলাফল পর্যালোচনা করুন।",
    "initiative": "বড় লক্ষ্যকে ছোট প্রথম পদক্ষেপে ভাগ করে শুরু করুন।",
    "communication": "স্পষ্ট ও সম্মানজনক যোগাযোগ করুন; গুরুত্বপূর্ণ তথ্য যাচাই করুন।",
    "learning": "বাস্তবসম্মত পড়ার পরিকল্পনা অনুসরণ করুন এবং যোগ্য শিক্ষকের মতামত নিন।",
    "discipline": "সহজ রুটিন, বাস্তবসম্মত লক্ষ্য ও নিয়মিত পর্যালোচনা রাখুন।",
    "relationships": "মন দিয়ে শুনুন; সীমারেখা, পারস্পরিক সম্মান ও সম্মতি বজায় রাখুন।",
    "harmony": "সহযোগিতা, সৃজনশীল কাজ ও শান্তভাবে মতবিরোধ সমাধানের সময় রাখুন।",
    "courage": "কঠিন কাজ ছোট ধাপে করুন এবং প্রয়োজনে সহায়তা নিন।",
    "adaptability": "মূল্যবোধ বজায় রেখে পরিস্থিতি অনুযায়ী পরিকল্পনা বদলান।",
    "reflection": "সংক্ষিপ্ত নোট রাখুন এবং তথ্য যাচাই করে সিদ্ধান্ত পুনর্বিবেচনা করুন।",
    "responsibility": "একটি নির্দিষ্ট দায়িত্ব বেছে নিয়ে নির্ভরযোগ্যভাবে সম্পন্ন করুন।",
    "analysis": "সিদ্ধান্তের আগে প্রমাণ, অনুমান ও বিকল্প তুলনা করুন।",
    "creativity": "সৃজনশীল অনুশীলনের জন্য নিয়মিত সময় রাখুন।",
    "practical_planning": "ইচ্ছাকে বাজেট, ক্যালেন্ডার বা তালিকায় রূপ দিন।",
    "patience": "ধাপে ধাপে লক্ষ্য নিন; প্রয়োজনীয় তথ্যের আগে সিদ্ধান্ত চাপিয়ে দেবেন না।",
}

THEME_ACTIONS_HI = {
    "leadership": "सप्ताह की एक स्पष्ट प्राथमिकता तय करें और परिणामों की समीक्षा करें।",
    "initiative": "बड़े लक्ष्य को छोटे पहले कदम में बाँटकर शुरू करें।",
    "communication": "स्पष्ट और सम्मानजनक संवाद करें; महत्वपूर्ण विवरण जाँचें।",
    "learning": "व्यावहारिक अध्ययन योजना अपनाएँ और योग्य शिक्षक से प्रतिक्रिया लें।",
    "discipline": "सरल दिनचर्या, यथार्थवादी लक्ष्य और नियमित समीक्षा रखें।",
    "relationships": "ध्यान से सुनें; सीमाओं, पारस्परिक सम्मान और सहमति का पालन करें।",
    "harmony": "सहयोग, रचनात्मक अभ्यास और शांतिपूर्ण संवाद के लिए समय रखें।",
    "courage": "कठिन काम छोटे चरणों में करें और ज़रूरत पर सहायता लें।",
    "adaptability": "मूल्यों को बनाए रखते हुए परिस्थितियों के अनुसार योजना बदलें।",
    "reflection": "संक्षिप्त डायरी रखें और तथ्य जुटाकर निर्णय पर पुनर्विचार करें।",
    "responsibility": "एक ठोस जिम्मेदारी चुनें और उसे भरोसेमंद ढंग से पूरा करें।",
    "analysis": "निर्णय से पहले प्रमाण, धारणाओं और विकल्पों की तुलना करें।",
    "creativity": "रचनात्मक अभ्यास के लिए नियमित समय रखें।",
    "practical_planning": "इरादों को बजट, कैलेंडर या चेकलिस्ट में बदलें।",
    "patience": "चरणबद्ध लक्ष्य रखें; आवश्यक जानकारी से पहले निर्णय न थोपें।",
}

LABELS = {
    "en": {
        "number_title": "NUMEROLOGY-LINKED DEVOTIONAL GUIDANCE",
        "palm_title": "PALM-OBSERVATION PRACTICAL GUIDANCE",
        "number": "Number", "basis": "Input basis", "graha": "Traditional graha link",
        "mantra": "Mantra", "yantra": "Yantra", "practice": "Practice",
        "observation": "Observation basis", "no_number": "No usable core number was supplied.",
        "no_palm": "No palm observations were supplied.",
        "no_catalogue": "No curated mantra/yantra entry exists for this graha in the current catalogue; no text is invented.",
        "palm_note": "No universal ritual remedy is assigned to palm features. These are reflective actions, not predictions.",
        "source": "Source note: number-to-graha correspondences vary by school; only Indian Ank Jyotish Moolank/Bhagyank are mapped here, consistent with the cited practitioner references. Pythagorean and Chaldean values are not converted into graha remedies. This is symbolic tradition, not a validated measure.",
        "limit": "No gemstone, health, lifespan, marriage-date or event prediction is inferred from palm features.",
    },
    "bn": {
        "number_title": "সংখ্যাতত্ত্ব-সংযুক্ত ভক্তিমূলক নির্দেশনা",
        "palm_title": "হস্তরেখা পর্যবেক্ষণভিত্তিক বাস্তব নির্দেশনা",
        "number": "সংখ্যা", "basis": "ইনপুটের ভিত্তি", "graha": "ঐতিহ্যগত গ্রহ-সংযোগ",
        "mantra": "মন্ত্র", "yantra": "যন্ত্র", "practice": "অনুশীলন",
        "observation": "পর্যবেক্ষণের ভিত্তি", "no_number": "ব্যবহারযোগ্য মূল সংখ্যা দেওয়া হয়নি।",
        "no_palm": "হস্তরেখার পর্যবেক্ষণ দেওয়া হয়নি।",
        "no_catalogue": "এই গ্রহের জন্য বর্তমান তালিকায় যাচাইকৃত মন্ত্র/যন্ত্র নেই; কোনো পাঠ বানিয়ে দেওয়া হয়নি।",
        "palm_note": "হস্তরেখার বৈশিষ্ট্যের জন্য কোনো সর্বজনীন আচারগত প্রতিকার নির্ধারণ করা হয়নি। এগুলি আত্মপর্যালোচনার কাজ, ভবিষ্যদ্বাণী নয়।",
        "source": "উৎস-টীকা: সংখ্যা-গ্রহের সম্পর্ক বিভিন্ন ধারায় ভিন্ন; এখানে কেবল ভারতীয় অঙ্কজ্যোতিষের মূলাঙ্ক/ভাগ্যাঙ্ককে উদ্ধৃত সূত্রের ভিত্তিতে গ্রহের সঙ্গে যুক্ত করা হয়েছে। পিথাগোরিয়ান ও ক্যালডীয় সংখ্যাকে গ্রহ-প্রতিকারে রূপান্তর করা হয়নি। এটি প্রতীকী ঐতিহ্য, যাচাইকৃত পরিমাপ নয়।",
        "limit": "হস্তরেখা থেকে রত্ন, স্বাস্থ্য, আয়ু, বিবাহের তারিখ বা ঘটনার পূর্বাভাস দেওয়া হয় না।",
    },
    "hi": {
        "number_title": "अंक-ज्योतिष आधारित भक्तिपरक मार्गदर्शन",
        "palm_title": "हस्त-अवलोकन आधारित व्यावहारिक मार्गदर्शन",
        "number": "अंक", "basis": "इनपुट आधार", "graha": "पारंपरिक ग्रह-संबंध",
        "mantra": "मंत्र", "yantra": "यंत्र", "practice": "अभ्यास",
        "observation": "अवलोकन आधार", "no_number": "कोई उपयोगी मूल अंक उपलब्ध नहीं है।",
        "no_palm": "हथेली के अवलोकन उपलब्ध नहीं हैं।",
        "no_catalogue": "इस ग्रह के लिए वर्तमान सूची में सत्यापित मंत्र/यंत्र प्रविष्टि नहीं है; कोई पाठ गढ़ा नहीं गया।",
        "palm_note": "हथेली की विशेषताओं के लिए कोई सार्वभौमिक अनुष्ठानिक उपाय निर्धारित नहीं है। ये आत्मचिंतन के अभ्यास हैं, भविष्यवाणी नहीं।",
        "source": "स्रोत टिप्पणी: अंक-ग्रह संबंध अलग-अलग परंपराओं में बदलते हैं; यहाँ केवल भारतीय अंक-ज्योतिष के मूलांक/भाग्यांक को उद्धृत संदर्भों के अनुसार ग्रह से जोड़ा गया है। पाइथागोरियन और कैल्डियन अंकों को ग्रह-उपाय में नहीं बदला गया। यह प्रतीकात्मक परंपरा है, सत्यापित माप नहीं।",
        "limit": "हथेली से रत्न, स्वास्थ्य, आयु, विवाह-तिथि या घटना की भविष्यवाणी नहीं की जाती।",
    },
}


def build_domain_remedy_guidance(numerology=None, palms=None, lang="en"):
    """Return separate, input-traceable Numerology and Palmistry guidance."""
    numerology = numerology if isinstance(numerology, dict) else {}
    palms = palms if isinstance(palms, dict) else {}
    code = lang if lang in LABELS else "en"
    labels = LABELS[code]
    actions = {"en": THEME_ACTIONS, "bn": THEME_ACTIONS_BN, "hi": THEME_ACTIONS_HI}[code]
    lines = ["[b]" + labels["number_title"] + "[/b]"]
    selected = {}
    for method, key in NUMEROLOGY_KEYS:
        value = (numerology.get(method) or {}).get(key)
        if isinstance(value, int) and 1 <= value <= 9:
            selected.setdefault(value, []).append(method + "." + key)
    if not selected:
        lines.append("• " + labels["no_number"])
    else:
        for number, origins in sorted(selected.items()):
            planet = NUMBER_LORDS[number]
            mantra = MANTRAS.get(planet)
            yantra = YANTRAS.get(planet)
            lines.extend([
                "• " + labels["number"] + " " + str(number) + " — " + labels["basis"] + ": " + ", ".join(origins),
                "  " + labels["graha"] + ": " + planet,
            ])
            if mantra:
                lines.extend([
                    "  " + labels["mantra"] + " (Sanskrit): " + mantra[0],
                    "  " + labels["mantra"] + " (Bengali): " + mantra[1],
                    "  " + labels["mantra"] + " (Roman): " + mantra[2],
                    "  " + labels["mantra"] + " (Devanagari): " + mantra[3],
                ])
            if yantra:
                lines.append("  " + labels["yantra"] + ": " + yantra)
            if not mantra or not yantra:
                lines.append("  " + labels["no_catalogue"])
            else:
                lines.append("  " + labels["practice"] + ": optional simple prayer or reflection; no purchase, fasting or fixed count is required.")
    lines.extend(["", labels["source"], "", "[b]" + labels["palm_title"] + "[/b]"])
    observed = []
    themes = set()
    for hand in ("left", "right"):
        hand_values = palms.get(hand) or {}
        for feature, value in hand_values.items():
            if feature == "mounts" or value in (None, "", "not_observed", "unclear", [], "not_assessed"):
                continue
            mapped = PALM_THEME.get(feature, {}).get(value, set())
            if mapped:
                themes.update(mapped)
                observed.append(hand + "." + feature + "=" + str(value))
    if not observed:
        lines.append("• " + labels["no_palm"])
    else:
        lines.append("• " + labels["observation"] + ": " + "; ".join(observed))
        for theme in sorted(themes):
            action = actions.get(theme)
            if action:
                lines.append("• " + THEME_LABELS.get(theme, theme.replace("_", " ")) + ": " + action)
    lines.extend(["• " + labels["palm_note"], "• " + labels["limit"]])
    return "\n".join(lines)
