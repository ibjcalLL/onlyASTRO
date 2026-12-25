"""Regression tests for Android UTF-8 Indic rendering in footer and Settings."""
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_android_renderer_uses_platform_indic_shaping_and_locale_fallback():
    source = (ROOT / "core" / "android_text_renderer.py").read_text(encoding="utf-8")
    assert "view.setTextLocale(Locale.forLanguageTag(" in source
    assert "_script_locale(plain_text, language_code=language_code)" in source
    assert "LocaleSpan(Locale.forLanguageTag(locale_tag))" in source
    assert '"Bengali": "bn-IN"' in source
    assert '"Devanagari": "hi-IN"' in source
    assert 'Typeface.create("sans-serif", Typeface.NORMAL)' in source
    assert "def _load_typeface" in source
    assert "Typeface.createFromFile(path)" in source


def test_footer_and_settings_route_indic_text_through_native_renderer():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    assert "render_android_text_bitmap(" in source
    assert "self.footer_messages[0], footer_path" in source
    assert "render_android_text_bitmap(" in source
    assert "description, native_path" in source
    assert "render_android_text_bitmap(" in source
    assert '("LANGUAGE","Choose English, বাংলা or हिन्दी reports' in source
    assert 'native_path = os.path.join(native_dir, safe_key + ".png")' in source


def test_footer_contains_bengali_unicode_text():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    assert "সব একসাথে: জ্যোতিষ, সংখ্যাতত্ত্ব, হস্তরেখা" in source
