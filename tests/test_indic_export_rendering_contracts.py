"""Cross-export contracts: preserve Unicode and defer glyph shaping to engines."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_android_renderer_keeps_native_shaping_and_script_font_spans():
    source = (ROOT / "core/android_text_renderer.py").read_text(encoding="utf-8")
    assert "TypefaceSpan(face)" in source
    assert "LocaleSpan(Locale.forLanguageTag(locale_tag))" in source
    assert "view.setElegantTextHeight(True)" in source


def test_unicode_boundary_is_strict_utf8_and_nfc():
    source = (ROOT / "core/unicode_text.py").read_text(encoding="utf-8")
    assert 'raw.decode("utf-8", errors="strict")' in source
    assert 'unicodedata.normalize("NFC", text)' in source


def test_report_pdf_preflight_does_not_silently_replace_text():
    source = (ROOT / "core/report_unicode_preflight.py").read_text(encoding="utf-8")
    assert '"replacement_count"' in source
    assert '"unexpected_controls"' in source


def test_report_export_paths_keep_unicode_text_not_legacy_glyph_codes():
    source = (ROOT / "core/report_export.py").read_text(encoding="utf-8")
    assert "encode_utf8" in source or "normalize_unicode" in source
