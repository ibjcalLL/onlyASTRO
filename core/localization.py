"""Centralized English, Bengali and Hindi interface/report translations.

Birth-detail entry fields intentionally remain English for consistent date/time
and place input. Report content is selectable in all three supported languages.
"""
LANGUAGES = {
    "en": "English",
    "bn": "বাংলা",
    "hi": "हिन्दी",
}

ALIASES = {
    "en": "en", "english": "en",
    "bn": "bn", "bengali": "bn", "বাংলা": "bn",
    "hi": "hi", "hindi": "hi", "हिन्दी": "hi", "हिंदी": "hi",
}

TEXT = {
    "en": {
        "title": "JyotiSangam",
        "subtitle": "Seven traditions. One comparative view.",
        "name": "Name",
        "date": "Date of birth (YYYY-MM-DD)",
        "time": "Time of birth (HH:MM, 24-hour)",
        "place": "Place of birth",
        "language": "Report language",
        "generate": "Generate comparative report",
        "dashboard": "Dashboard",
        "report": "My Report",
        "history": "History",
        "strong": "Strong Points",
        "weak": "Weak Points",
        "problems": "Problems to watch",
        "systems": "Seven-system comparison",
        "remedies": "Yantra & Mantra remedies",
        "concordance": "Sangam Concordance Index",
        "positions": "Vedic planetary positions",
        "copy": "Copy report",
        "saved": "Saved reports",
        "disclaimer": "For cultural and spiritual reflection only; not scientifically validated prediction or professional advice.",
        "approximation": "Some methods use simplified educational approximations; verify important chart details independently.",
    },
    "bn": {
        "title": "জ্যোতিসঙ্গম",
        "subtitle": "সাতটি জ্যোতিষধারা, একটি তুলনামূলক বিশ্লেষণ।",
        "name": "নাম",
        "date": "জন্মতারিখ (YYYY-MM-DD)",
        "time": "জন্মসময় (HH:MM, ২৪-ঘণ্টা)",
        "place": "জন্মস্থান",
        "language": "ফলাফলের ভাষা",
        "generate": "তুলনামূলক প্রতিবেদন তৈরি করুন",
        "dashboard": "ড্যাশবোর্ড",
        "report": "আমার প্রতিবেদন",
        "history": "ইতিহাস",
        "strong": "শক্তিশালী দিক",
        "weak": "দুর্বল দিক",
        "problems": "যে বিষয়গুলিতে সতর্ক থাকবেন",
        "systems": "সাত-পদ্ধতির তুলনা",
        "remedies": "যন্ত্র ও মন্ত্রের প্রতিকার",
        "concordance": "সঙ্গম সামঞ্জস্য সূচক",
        "positions": "বৈদিক গ্রহের অবস্থান",
        "copy": "প্রতিবেদন কপি করুন",
        "saved": "সংরক্ষিত প্রতিবেদন",
        "disclaimer": "শুধুমাত্র সাংস্কৃতিক ও আধ্যাত্মিক ভাবনার জন্য; এটি বৈজ্ঞানিকভাবে প্রমাণিত ভবিষ্যদ্বাণী বা পেশাগত পরামর্শ নয়।",
        "approximation": "কিছু পদ্ধতিতে সরলীকৃত শিক্ষামূলক গণনা ব্যবহৃত হয়েছে; গুরুত্বপূর্ণ তথ্য স্বাধীনভাবে যাচাই করুন।",
    },
    "hi": {
        "title": "ज्योतिसंगम",
        "subtitle": "सात परंपराएँ, एक तुलनात्मक दृष्टि।",
        "name": "नाम",
        "date": "जन्म तिथि (YYYY-MM-DD)",
        "time": "जन्म समय (HH:MM, 24-घंटे)",
        "place": "जन्म स्थान",
        "language": "रिपोर्ट की भाषा",
        "generate": "तुलनात्मक रिपोर्ट बनाएँ",
        "dashboard": "डैशबोर्ड",
        "report": "मेरी रिपोर्ट",
        "history": "इतिहास",
        "strong": "मजबूत पक्ष",
        "weak": "कमज़ोर पक्ष",
        "problems": "ध्यान देने योग्य समस्याएँ",
        "systems": "सात-पद्धति तुलना",
        "remedies": "यंत्र और मंत्र उपाय",
        "concordance": "संगम सहमति सूचकांक",
        "positions": "वैदिक ग्रह स्थिति",
        "copy": "रिपोर्ट कॉपी करें",
        "saved": "सहेजी गई रिपोर्ट",
        "disclaimer": "केवल सांस्कृतिक और आध्यात्मिक चिंतन हेतु; यह वैज्ञानिक रूप से प्रमाणित भविष्यवाणी या पेशेवर सलाह नहीं है।",
        "approximation": "कुछ पद्धतियों में सरल शैक्षिक अनुमान उपयोग किए गए हैं; महत्वपूर्ण विवरण स्वतंत्र रूप से जाँचें।",
    },
}


def normalize_language(language):
    """Return a supported language code; unknown values safely use English."""
    if language is None:
        return "en"
    return ALIASES.get(str(language).strip().casefold(), "en")


def t(language, key):
    """Translate a key with a predictable English fallback."""
    code = normalize_language(language)
    return TEXT.get(code, TEXT["en"]).get(key, TEXT["en"].get(key, key))

def audit_translation_catalog(catalog=None):
    """Audit language-key parity, non-empty values and format placeholders.

    The audit checks translation completeness, not linguistic correctness.
    Human/native-speaker review is still required for meaning, terminology,
    grammar, tone and cultural appropriateness.
    """
    from string import Formatter

    source = TEXT if catalog is None else catalog
    if not isinstance(source, dict) or "en" not in source or not isinstance(source["en"], dict):
        raise ValueError("Translation catalog must contain an English mapping.")

    baseline = set(source["en"])
    issues = []
    language_results = {}
    formatter = Formatter()

    def placeholders(value):
        try:
            return {
                field_name for _, field_name, _, _ in formatter.parse(value)
                if field_name is not None
            }
        except ValueError:
            return None

    for code, entries in source.items():
        if not isinstance(code, str) or not isinstance(entries, dict):
            issues.append({"language": str(code), "issue": "language entries must be a mapping"})
            continue
        keys = set(entries)
        missing = sorted(baseline - keys)
        extra = sorted(keys - baseline)
        empty = sorted(
            key for key, value in entries.items()
            if not isinstance(value, str) or not value.strip()
        )
        placeholder_mismatches = []
        for key in sorted(baseline & keys):
            english_value = source["en"].get(key)
            translated_value = entries.get(key)
            if not isinstance(english_value, str) or not isinstance(translated_value, str):
                continue
            expected = placeholders(english_value)
            actual = placeholders(translated_value)
            if expected is None or actual is None or expected != actual:
                placeholder_mismatches.append(key)
        language_results[code] = {
            "key_count": len(entries),
            "missing_keys": missing,
            "extra_keys": extra,
            "empty_or_non_text_values": empty,
            "placeholder_mismatches": placeholder_mismatches,
            "complete": not (missing or extra or empty or placeholder_mismatches),
        }
        for issue in missing:
            issues.append({"language": code, "key": issue, "issue": "missing translation"})
        for issue in extra:
            issues.append({"language": code, "key": issue, "issue": "unexpected translation key"})
        for issue in empty:
            issues.append({"language": code, "key": issue, "issue": "empty or non-text translation"})
        for issue in placeholder_mismatches:
            issues.append({"language": code, "key": issue, "issue": "format placeholder mismatch"})

    return {
        "baseline_language": "en",
        "languages_checked": sorted(language_results),
        "language_results": language_results,
        "issue_count": len(issues),
        "issues": issues,
        "key_parity_complete": not issues,
        "human_translation_review_required": True,
    }
