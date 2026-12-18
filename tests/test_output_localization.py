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
