"""Regression tests for Bengali, Hindi and Sanskrit shaping policy.

These tests validate Unicode preservation, semantic font selection and
language-aware Android font-run configuration. Visual acceptance still
requires rendering screenshots on supported Android versions.
"""
import unicodedata

from core.android_text_renderer import script_font_runs
from core.indic_alignment import grapheme_clusters
from core.indic_languages import font_for_text


BENGALI_CASES = (
    "ক", "ক্যা", "কা", "কে", "কো", "কৈ", "কৌ",
    "কি", "কী", "কু", "কূ", "ক্যু", "কর্তৃ", "কৃ",
    "ক্রি", "ক্রু", "ক্রে", "ক্রৈ", "ক্রৌ", "ক্যি",
    "ক্ষ", "জ্ঞ", "শ্রদ্ধা", "র্ক", "কাঁ",
)
HINDI_CASES = (
    "कि", "की", "कु", "कू", "कृ", "क्रि", "क्षि",
    "प्रार्थना", "हिन्दी", "श्रद्धा", "क्\u200dष",
)
SANSKRIT_CASES = (
    "ॐ नमः शिवाय", "कर्मण्येवाधिकारस्ते", "शान्तिः",
    "र्क", "क्रि", "कृ", "ॐ", "अग्निमीळे पुरोहितम्",
)


def _assert_preserved(text):
    normalized = unicodedata.normalize("NFC", text)
    clusters = grapheme_clusters(normalized)
    assert "".join(cluster.text for cluster in clusters) == normalized
    assert all(cluster.text for cluster in clusters)


def test_bengali_orthographic_samples_are_preserved_and_one_font_run():
    for sample in BENGALI_CASES:
        _assert_preserved(sample)
        runs = script_font_runs(sample, language_code="bn")
        assert len(runs) == 1, sample
        assert runs[0][2] == "NotoSansBengali.ttf", sample


def test_hindi_samples_use_devanagari_font_and_keep_conjuncts_in_run():
    for sample in HINDI_CASES:
        _assert_preserved(sample)
        runs = script_font_runs(sample, language_code="hi")
        assert len(runs) == 1, sample
        assert runs[0][2] == "NotoSansDevanagari.ttf", sample
        assert runs[0][3] == "hi-IN", sample


def test_sanskrit_uses_specialist_tiro_font_even_without_vedic_accents():
    for sample in SANSKRIT_CASES:
        _assert_preserved(sample)
        runs = script_font_runs(sample, language_code="sa")
        assert len(runs) == 1, sample
        assert runs[0][2] == "TiroDevanagariSanskrit.ttf", sample
        assert runs[0][3] == "sa-IN", sample


def test_vedic_marks_trigger_sanskrit_font_when_language_not_explicit():
    sample = "अ॒ग्निमीळे"
    runs = script_font_runs(sample)
    assert len(runs) == 1
    assert runs[0][2] == "TiroDevanagariSanskrit.ttf"
    assert runs[0][3] == "sa-IN"


def test_language_font_policy_does_not_confuse_hindi_and_sanskrit():
    sample = "कर्म"
    assert font_for_text(sample, "sa") == "TiroDevanagariSanskrit.ttf"
    assert font_for_text(sample, "hi") == "NotoSansDevanagari.ttf"
