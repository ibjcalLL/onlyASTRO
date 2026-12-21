"""Selected-language coverage for the independently generated report modes."""

from core.report_modes import (
    build_numerology_report,
    build_overall_prediction,
    build_palmistry_report,
)


def test_numerology_method_and_field_labels_follow_selected_language():
    data = {"Pythagorean": {"life_path": 7, "birth_number": 3, "personal_year": 2027}}
    bn = build_numerology_report(data, "bn")
    hi = build_numerology_report(data, "hi")
    assert "পাইথাগোরীয়" in bn
    assert "জীবনপথ সংখ্যা" in bn
    assert "ব্যক্তিগত বছর" in bn
    assert "पाइथागोरियन" in hi
    assert "जीवन पथ अंक" in hi
    assert "व्यक्तिगत वर्ष" in hi
    assert "7" in bn and "7" in hi and "2027" in bn and "2027" in hi


def test_overall_report_translates_generated_numerology_and_palm_labels():
    numerology = {"Chaldean": {"life_path": 5, "birth_number": 2}}
    palms = {"left": {"life_line": "clear"}, "right": {"head_line": "long"}}
    bn = build_overall_prediction({}, numerology, palms, [], "bn")
    hi = build_overall_prediction({}, numerology, palms, [], "hi")
    assert "ক্যালডীয়" in bn and "জীবনপথ সংখ্যা" in bn
    assert "জীবনরেখা" in bn and "মস্তিষ্করেখা" in bn
    assert "कैल्डियन" in hi and "जीवन पथ अंक" in hi
    assert "जीवन रेखा" in hi and "मस्तिष्क रेखा" in hi
    # Observation values are user-entered evidence and must not be rewritten.
    assert "clear" in bn and "long" in hi


def test_palmistry_report_disclosures_are_translated_not_english_fallbacks():
    bn = build_palmistry_report({}, "bn")
    hi = build_palmistry_report({}, "hi")
    assert "আঙুলের ছাপের শ্রেণিবিন্যাস" in bn
    assert "বৈজ্ঞানিকভাবে যাচাইকৃত পদ্ধতি নয়" in bn
    assert "अंगुली-छाप वर्गीकरण" in hi
    assert "वैज्ञानिक रूप से प्रमाणित विधि नहीं" in hi
    assert "Fingerprint classification" not in bn
    assert "Palmistry is a cultural" not in hi
