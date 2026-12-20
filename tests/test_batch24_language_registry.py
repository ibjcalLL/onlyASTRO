from core.indic_languages import LANGUAGES, FONT_FILES


def test_language_registry_has_unique_codes_and_available_primary_fonts():
    assert len(LANGUAGES) == 22
    assert len(set(LANGUAGES)) == len(LANGUAGES)
    for spec in LANGUAGES.values():
        assert spec.code
        assert spec.primary_script in FONT_FILES
        assert spec.primary_script in spec.scripts
