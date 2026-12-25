"""Consistent Android shaping for Bengali and Devanagari UI text.

This adapter keeps app-level script/font policy in one place. Android TextView
uses HarfBuzz for Indic shaping; full Noto text faces provide complete vowel
sign and conjunct metrics for small footer and settings labels.
"""
from core.unicode_text import normalize_unicode

INDIC_UI_FONT_OVERRIDES = {
    "Bengali": "NotoSansBengali.ttf",
    "Devanagari": "NotoSansDevanagari.ttf",
}


def render_indic_script_diacritic_aligned_bitmap(
    text,
    output_path,
    width_px,
    font_size_sp=13,
    text_color="#EEF0F8",
    language_code=None,
):
    """Render normalized Indic text with script-specific Android font spans."""
    from core.android_text_renderer import render_android_text_bitmap

    font_overrides = dict(INDIC_UI_FONT_OVERRIDES)
    if str(language_code or "").lower() in ("sa", "sanskrit"):
        # Sanskrit shares Devanagari with Hindi but uses a specialist
        # Devanagari typeface for mantra and scholarly text.
        font_overrides["Devanagari"] = "TiroDevanagariSanskrit.ttf"
    return render_android_text_bitmap(
        normalize_unicode(text),
        output_path,
        width_px,
        font_size_sp=font_size_sp,
        text_color=text_color,
        script_font_overrides=font_overrides,
        language_code=language_code,
    )
