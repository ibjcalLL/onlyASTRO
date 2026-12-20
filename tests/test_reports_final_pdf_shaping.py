from core.indic_languages import FONT_FILES, LANGUAGES


def test_scheduled_language_registry_has_font_for_each_primary_script():
    assert len(LANGUAGES) == 22
    for language in LANGUAGES.values():
        assert language.primary_script in FONT_FILES


def test_bengali_hindi_and_english_pdf_fonts_are_registered():
    assert FONT_FILES["Bengali"] == "NotoSansBengali.ttf"
    assert FONT_FILES["Devanagari"] == "NotoSansDevanagari.ttf"
    assert FONT_FILES["Latin"] == "NotoSans.ttf"
