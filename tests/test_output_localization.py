from core.output_localization import localize_report_output


def test_report_output_localization_keeps_english_input_values():
    source = "Left hand: long fingers; life_path: 7"
    bengali = localize_report_output(source, "bn")
    hindi = localize_report_output(source, "hi")
    assert "বাম হাত" in bengali
    assert "जीवन पथ अंक" in hindi
    assert "7" in bengali and "7" in hindi


def test_report_output_localization_translates_forecast_phrases():
    source = (
        "No major weakness is flagged by this simplified model. "
        "Avoid overcommitment; review practical constraints before major decisions."
    )
    assert "বড় কোনো দুর্বলতা" in localize_report_output(source, "bn")
    assert "कोई बड़ी कमजोरी" in localize_report_output(source, "hi")


def test_english_report_output_is_unchanged():
    source = "Left hand: life_path: 7"
    assert localize_report_output(source, "en") == source


def test_report_headings_and_astrology_terms_translate_to_bengali_and_hindi():
    source = "OVERALL PREDICTION\\nPLANETARY POSITIONS\\nASCENDANT\\nNAKSHATRA\\nYear: 2027"
    bengali = localize_report_output(source, "bn")
    hindi = localize_report_output(source, "hi")
    assert "সামগ্রিক ভবিষ্যৎ নির্দেশনা" in bengali
    assert "গ্রহের অবস্থান" in bengali
    assert "समग्र भविष्य मार्गदर्शन" in hindi
    assert "ग्रहों की स्थिति" in hindi
    assert "2027" in bengali and "2027" in hindi


def test_dynamic_forecast_and_integrated_sections_translate_without_touching_values():
    source = (
        "FIVE-YEAR FUTURE GUIDANCE\\n"
        "Sidereal transit snapshot (15th, 12:00 UTC)\\n"
        "No generated Dasha coverage\\n"
        "No Jupiter, Saturn or Mars sign ingress in the selected window.\\n"
        "Year: 2027\\n"
        "Personal year: 8\\n"
        "Core-number comparison: 7 / 8"
    )
    bengali = localize_report_output(source, "bn")
    hindi = localize_report_output(source, "hi")
    for translated in (bengali, hindi):
        assert "2027" in translated
        assert "8" in translated
        assert "7 / 8" in translated
        assert "FIVE-YEAR FUTURE GUIDANCE" not in translated
        assert "Sidereal transit snapshot" not in translated
        assert "No generated Dasha coverage" not in translated
    assert "পাঁচ বছরের ভবিষ্যৎ নির্দেশনা" in bengali
    assert "পাঁচ-वर्षीय" not in bengali
    assert "पाँच-वर्षीय भविष्य मार्गदर्शन" in hindi


def test_integrated_evidence_labels_and_manual_observation_values_are_preserved():
    source = (
        "Vedic sidereal: Ascendant Aries; KP layer: star lord Moon\\n"
        "Supportive chart indicators: Jupiter in Cancer\\n"
        "Left hand: long"
    )
    bengali = localize_report_output(source, "bn")
    hindi = localize_report_output(source, "hi")
    assert "বৈদিক নিরয়ণ" in bengali and "বৃহস্পতি" in bengali
    assert "वैदिक निरयण" in hindi and "बृहस्पति" in hindi
    assert "Aries" in bengali and "Cancer" in hindi
    assert "long" in bengali and "long" in hindi
