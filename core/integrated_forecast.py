"""Bridge the comparative report inputs to the dated forecast engine.

Only the astrology forecast engine supplies dated month/year windows. Numerology
and manual palm observations remain contextual domains and are never promoted
into independent event-timing evidence.
"""
from core.forecast_engine import build_future_forecast
from core.integrated_engine import build_integrated_comparison


def build_integrated_forecast(
    chart, birth_date, numerology=None, palms=None, remedies=None,
    lang="en", start_year=None, years=5, forecast_kind="both",
):
    """Return a forecast with explicit cross-domain coverage and timing limits."""
    if not isinstance(chart, dict):
        raise TypeError("Chart input must be a mapping.")
    if not isinstance(birth_date, str):
        raise TypeError("Birth date must be an ISO-8601 date string.")
    from datetime import date
    try:
        date.fromisoformat(birth_date)
    except ValueError as exc:
        raise ValueError("Birth date must use ISO-8601 YYYY-MM-DD format.") from exc
    if forecast_kind not in ("both", "yearly", "monthly"):
        raise ValueError("forecast_kind must be 'both', 'yearly' or 'monthly'.")
    lang = lang if lang in ("en", "bn", "hi") else "en"

    comparison = build_integrated_comparison(chart, numerology, palms)
    forecast = build_future_forecast(
        chart, birth_date, numerology=numerology, palms=palms,
        remedies=remedies, lang=lang, start_year=start_year,
        years=years, forecast_kind=forecast_kind,
    )
    labels = {
        "en": ("COMPARATIVE EVIDENCE COVERAGE", "Dated timing basis",
               "Only the astrology transit/dasha engine supplies dated forecast windows. Numerology and manual palm observations are contextual, not independent event timers."),
        "bn": ("সমন্বিত প্রমাণের পরিধি", "তারিখভিত্তিক সময়ের ভিত্তি",
               "শুধু জ্যোতিষের গোচর/দশা ইঞ্জিন তারিখভিত্তিক পূর্বাভাস দেয়। সংখ্যাতত্ত্ব ও হাতে-লেখা হস্তরেখার পর্যবেক্ষণ প্রাসঙ্গিক তথ্য, স্বাধীন সময়-নির্ধারক নয়।"),
        "hi": ("तुलनात्मक साक्ष्य कवरेज", "दिनांकित समय का आधार",
               "केवल ज्योतिषीय गोचर/दशा इंजन दिनांकित पूर्वानुमान अवधि देता है। अंक ज्योतिष और मैन्युअल हस्तरेखा अवलोकन संदर्भ हैं, स्वतंत्र घटना-समय निर्धारक नहीं।"),
    }
    title, timing, note = labels.get(lang, labels["en"])
    domain_labels = {
        "en": {"Astronomy": "Astronomy", "Astrology": "Astrology",
               "Numerology": "Numerology", "Palmistry": "Palmistry",
               "available": "available", "missing": "missing"},
        "bn": {"Astronomy": "জ্যোতির্বিজ্ঞান", "Astrology": "জ্যোতিষ",
               "Numerology": "সংখ্যাতত্ত্ব", "Palmistry": "হস্তরেখা",
               "available": "উপলব্ধ", "missing": "অনুপস্থিত"},
        "hi": {"Astronomy": "खगोल विज्ञान", "Astrology": "ज्योतिष",
               "Numerology": "अंक ज्योतिष", "Palmistry": "हस्तरेखा",
               "available": "उपलब्ध", "missing": "अनुपलब्ध"},
    }
    names = domain_labels.get(lang, domain_labels["en"])
    coverage = comparison.get("domain_coverage")
    if not isinstance(coverage, dict):
        raw_domains = comparison.get("domains", {})
        coverage = {
            name: {
                "available": bool(data.get("available")) if isinstance(data, dict) else False,
                "evidence_count": data.get("evidence_count", 0) if isinstance(data, dict) else 0,
            }
            for name, data in raw_domains.items()
        } if isinstance(raw_domains, dict) else {}
    coverage_lines = [
        "• " + names.get(name, name) + ": " + names["available" if data.get("available") else "missing"]
        + " (" + str(data.get("evidence_count", 0)) + " evidence items)"
        for name, data in coverage.items() if isinstance(data, dict)
    ]
    # The production comparison engine supplies these summaries. Keep the
    # bridge resilient to partial payloads from cached/older callers and tests.
    available_count = sum(
        1 for data in coverage.values()
        if isinstance(data, dict) and data.get("available")
    )
    tradition_count = sum(
        1 for name in ("Astrology", "Numerology", "Palmistry")
        if isinstance(coverage.get(name), dict) and coverage[name].get("available")
    )
    coverage_summary = comparison.get(
        "coverage", f"{available_count}/4 domains supplied usable evidence"
    )
    tradition_summary = comparison.get(
        "tradition_coverage",
        f"{tradition_count}/3 interpretive traditions supplied usable evidence",
    )
    agreement_rule = comparison.get(
        "agreement_rule",
        "Cross-domain themes require agreement from at least two distinct interpretive traditions.",
    )
    prefix = "\n".join((
        "[b]" + title + "[/b]",
        "• " + str(coverage_summary),
        *coverage_lines,
        "• " + str(tradition_summary),
        "• " + str(agreement_rule),
        "[b]" + timing + "[/b]",
        "• " + note,
        "",
    ))
    return prefix + forecast
