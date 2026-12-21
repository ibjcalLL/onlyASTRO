from core.forecast_engine import build_future_forecast


def test_forecast_localization_keeps_native_script_content():
    chart = {"ascendant": 100.0, "strength_rows": [
        {"planet": "Jupiter", "sign": "Cancer", "house": 9, "score": 2}
    ]}
    expected = {
        "en": "STRONG POINTS",
        "bn": "শক্তিশালী দিক",
        "hi": "मजबूत पक्ष",
    }
    for language, heading in expected.items():
        report = build_future_forecast(
            chart, "1990-01-01", numerology=None, palms={}, remedies=[],
            lang=language, start_year=2027, years=1,
        )
        assert heading in report
        assert "2027" in report
        assert "Personal month:" not in report or language == "en"


def test_all_report_builders_emit_selected_language_for_dynamic_sections():
    from core.report_modes import (
        build_overall_prediction, build_numerology_report, build_palmistry_report,
    )
    from core.integrated_forecast import build_integrated_forecast
    from core.special_comparative_report import build_special_comparative_report
    from core.traditional_remedy_report import build_traditional_remedy_report
    from core.unified_reading import build_unified_section

    chart = {
        "ascendant": 100.0,
        "strength_rows": [
            {"planet": "Jupiter", "sign": "Cancer", "house": 9, "score": 2},
        ],
        "positions": {"Jupiter": 100.0},
        "systems": {},
    }
    numerology = {"Pythagorean": {"life_path": 7, "personal_year": 8}}
    palms = {"left": {"life_line_quality": "clear"}, "right": {"head_line": "long"}}
    remedies = []

    expected = {
        "bn": {
            "overall": "সামগ্রিক জীবন-ইঙ্গিত",
            "numerology": "বিস্তারিত সংখ্যাতত্ত্ব প্রতিবেদন",
            "palmistry": "বিস্তারিত হস্তরেখা প্রতিবেদন",
            "forecast": "শক্তিশালী দিক",
            "integrated": "সমন্বিত প্রমাণের পরিধি",
            "comparative": "সমন্বিত বিশেষ তুলনামূলক",
            "remedies": "ঐতিহ্যগত প্রতিকার",
            "unified": "সমন্বিত তুলনামূলক বিশ্লেষণ",
        },
        "hi": {
            "overall": "समग्र जीवन दृष्टि",
            "numerology": "विस्तृत अंक ज्योतिष रिपोर्ट",
            "palmistry": "विस्तृत हस्तरेखा रिपोर्ट",
            "forecast": "मजबूत पक्ष",
            "integrated": "तुलनात्मक साक्ष्य कवरेज",
            "comparative": "एकीकृत विशेष तुलनात्मक",
            "remedies": "पारंपरिक उपाय",
            "unified": "तुलनात्मक संयुक्त एकीकृत विश्लेषण",
        },
    }

    for language, labels in expected.items():
        outputs = {
            "overall": build_overall_prediction(chart, numerology, palms, remedies, language),
            "numerology": build_numerology_report(numerology, language),
            "palmistry": build_palmistry_report(palms, language),
            "forecast": build_future_forecast(
                chart, "1990-01-01", numerology, palms, remedies,
                language, start_year=2027, years=1, forecast_kind="yearly",
            ),
            "integrated": build_integrated_forecast(
                chart, "1990-01-01", numerology, palms, remedies,
                language, start_year=2027, years=1, forecast_kind="yearly",
            ),
            "comparative": build_special_comparative_report(
                chart, numerology, palms, remedies, language,
            ),
            "remedies": build_traditional_remedy_report(chart, language),
            "unified": build_unified_section(
                chart, numerology, palms, remedies, language,
            ),
        }
        for section, expected_heading in labels.items():
            assert expected_heading in outputs[section], (language, section)
        assert "2027" in outputs["forecast"]
        assert "clear" in outputs["overall"]
        assert "long" in outputs["palmistry"]


def test_selected_language_does_not_translate_user_entered_observations():
    from core.report_modes import build_palmistry_report

    palms = {"left": {"life_line_quality": "clear"}, "right": {"head_line": "long"}}
    for language in ("bn", "hi"):
        report = build_palmistry_report(palms, language)
        assert "clear" in report
        assert "long" in report
