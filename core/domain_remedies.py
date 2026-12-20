"""Cautious Numerology and Palmistry guidance mappings.

Numerology devotional links use the app's declared Indian Ank Jyotish number-to-
graha correspondence and its curated planetary mantra/yantra catalogue.
Palm observations are not assigned universal ritual remedies: the catalogue
returns practical reflection prompts only, because no standard palmistry remedy
canon is established by the supplied observations.
"""
from core.astro_engine import MANTRAS, YANTRAS
from core.integrated_engine import NUMBER_LORDS, PALM_THEME, THEME_LABELS

NUMEROLOGY_KEYS = (
    ("Pythagorean", "life_path"),
    ("Pythagorean", "expression"),
    ("Pythagorean Extended", "soul_urge"),
    ("Pythagorean Extended", "personality"),
    ("Pythagorean Extended", "birthday_number"),
    ("Pythagorean Extended", "attitude_number"),
    ("Indian Ank Jyotish (birth-number layer)", "moolank"),
    ("Indian Ank Jyotish (birth-number layer)", "bhagyank"),
)

THEME_ACTIONS = {
    "leadership": "Set one clear weekly priority and review outcomes without taking on every task.",
    "initiative": "Break a meaningful goal into a small first action and complete it consistently.",
    "communication": "Practise clear, respectful communication and verify important details in writing.",
    "learning": "Follow a manageable study plan and seek feedback from a qualified teacher.",
    "discipline": "Use a simple routine, realistic milestones and regular progress reviews.",
    "relationships": "Practise listening, boundaries, mutual respect and consent.",
    "harmony": "Make time for cooperation, creative activity and calm conflict resolution.",
    "courage": "Prepare for difficult tasks in small steps and seek support when needed.",
    "adaptability": "Review changing circumstances and adjust plans without abandoning core values.",
    "reflection": "Keep a brief journal and revisit decisions after gathering relevant facts.",
    "responsibility": "Choose one concrete responsibility and follow it through reliably.",
    "analysis": "Compare evidence, assumptions and alternatives before deciding.",
    "creativity": "Reserve regular time for creative practice and experimentation.",
    "practical_planning": "Translate intentions into a budget, calendar or checklist.",
    "patience": "Use staged goals and avoid forcing decisions before essential information is available.",
}


def build_domain_remedy_guidance(numerology=None, palms=None, lang="en"):
    """Return separate, input-traceable Numerology and Palmistry guidance."""
    numerology = numerology if isinstance(numerology, dict) else {}
    palms = palms if isinstance(palms, dict) else {}
    code = lang if lang in ("en", "bn", "hi") else "en"
    labels = {
        "en": ("NUMEROLOGY-LINKED DEVOTIONAL GUIDANCE", "PALM-OBSERVATION PRACTICAL GUIDANCE",
               "Number", "Input basis", "Traditional graha link", "Mantra", "Yantra",
               "No usable core number was supplied.", "No palm observations were supplied.",
               "No universal ritual remedy is assigned to palm features. These are reflective actions, not predictions.",
               "Traditional number-to-graha associations vary by school; this report uses the app's declared Indian Ank Jyotish mapping. Optional devotional practice is not a guaranteed result."),
        "bn": ("সংখ্যাতত্ত্ব-সংযুক্ত ভক্তিমূলক নির্দেশনা", "হস্তরেখা পর্যবেক্ষণভিত্তিক বাস্তব নির্দেশনা",
               "সংখ্যা", "ইনপুটের ভিত্তি", "ঐতিহ্যগত গ্রহ-সংযোগ", "মন্ত্র", "যথেষ্ট মূল সংখ্যা দেওয়া হয়নি।",
               "হস্তরেখার পর্যবেক্ষণ দেওয়া হয়নি।", "হস্তরেখার বৈশিষ্ট্যের জন্য কোনো সর্বজনীন আচারগত প্রতিকার নির্ধারণ করা হয়নি। এগুলি আত্মপর্যালোচনার কাজ, ভবিষ্যদ্বাণী নয়।",
               "সংখ্যা-গ্রহের ঐতিহ্যগত সম্পর্ক বিভিন্ন ধারায় ভিন্ন; এখানে অ্যাপের ঘোষিত ভারতীয় অঙ্কজ্যোতিষ মানচিত্র ব্যবহৃত হয়েছে। ঐচ্ছিক ভক্তিমূলক অনুশীলন নিশ্চিত ফল নয়।"),
        "hi": ("अंक-ज्योतिष आधारित भक्तिपरक मार्गदर्शन", "हस्त-अवलोकन आधारित व्यावहारिक मार्गदर्शन",
               "अंक", "इनपुट आधार", "पारंपरिक ग्रह-संबंध", "मंत्र", "यंत्र", "कोई उपयोगी मूल अंक उपलब्ध नहीं है।",
               "हथेली के अवलोकन उपलब्ध नहीं हैं।", "हथेली की विशेषताओं के लिए कोई सार्वभौमिक अनुष्ठानिक उपाय निर्धारित नहीं किया गया है। ये आत्मचिंतन के अभ्यास हैं, भविष्यवाणी नहीं।",
               "अंक-ग्रह संबंध अलग-अलग परंपराओं में बदलते हैं; यहाँ ऐप का घोषित भारतीय अंक-ज्योतिष मानचित्र है। वैकल्पिक भक्ति अभ्यास निश्चित परिणाम नहीं है।"),
    }[code]
    title_num, title_palm, number_label, basis_label, graha_label, mantra_label, yantra_label, no_num, no_palm, palm_note, caution = labels
    lines = ["[b]" + title_num + "[/b]"]
    selected = {}
    for method, key in NUMEROLOGY_KEYS:
        value = (numerology.get(method) or {}).get(key)
        if isinstance(value, int) and 1 <= value <= 9:
            selected.setdefault(value, []).append(method + "." + key)
    if not selected:
        lines.append("• " + no_num)
    else:
        for number, origins in sorted(selected.items()):
            planet = NUMBER_LORDS[number]
            mantra = MANTRAS.get(planet)
            yantra = YANTRAS.get(planet)
            lines.extend([
                "• " + number_label + " " + str(number) + " — " + basis_label + ": " + ", ".join(origins),
                "  " + graha_label + ": " + planet,
            ])
            if mantra:
                lines.extend([
                    "  " + mantra_label + " (Sanskrit): " + mantra[0],
                    "  " + mantra_label + " (Bengali): " + mantra[1],
                    "  " + mantra_label + " (Roman): " + mantra[2],
                    "  " + mantra_label + " (Devanagari): " + mantra[3],
                ])
            if yantra:
                lines.append("  " + yantra_label + ": " + yantra)
            lines.append("  Practice: optional, simple prayer or reflection; no purchase, fasting or fixed count is required.")
    lines.extend(["", caution, "", "[b]" + title_palm + "[/b]"])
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
        lines.append("• " + no_palm)
    else:
        lines.append("• Observation basis: " + "; ".join(observed))
        for theme in sorted(themes):
            action = THEME_ACTIONS.get(theme)
            if action:
                lines.append("• " + THEME_LABELS.get(theme, theme.replace("_", " ")) + ": " + action)
    lines.extend(["• " + palm_note,
                  "• No gemstone, health, lifespan, marriage-date or event prediction is inferred from palm features."])
    return "\n".join(lines)
