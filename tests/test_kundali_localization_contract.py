from core.kundali_localization_contract import kundali_labels,audit_kundali_locales
def test_supported_languages_have_eight_labels():
    assert audit_kundali_locales()["valid"]
    assert all(len(kundali_labels(lang))==8 for lang in ("en","bn","hi"))
def test_locale_region_uses_base_language():
    assert kundali_labels("bn-IN")==kundali_labels("bn")
