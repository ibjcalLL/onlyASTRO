"""Regression tests for UTF-8, Unicode normalization and Indic script runs."""
import unittest
from pathlib import Path

from core.indic_languages import FONT_FILES, LANGUAGES
from core.unicode_text import (
    decode_utf8,
    encode_utf8,
    font_filename,
    normalize_unicode,
    script_runs,
)


class UnicodeTextPipelineTests(unittest.TestCase):
    def test_utf8_round_trip_preserves_all_scheduled_language_samples(self):
        samples = (
            "অসমীয়া", "বাংলা", "बर'", "डोगरी", "ગુજરાતી", "हिन्दी",
            "ಕನ್ನಡ", "कॉशुर", "कोंकणी", "मैथिली", "മലയാളം", "মৈতৈলোন্",
            "मराठी", "नेपाली", "ଓଡ଼ିଆ", "ਪੰਜਾਬੀ", "संस्कृतम्",
            "ᱥᱟᱱᱛᱟᱲᱤ", "سنڌي", "தமிழ்", "తెలుగు", "اردو",
        )
        for sample in samples:
            with self.subTest(sample=sample):
                self.assertEqual(decode_utf8(encode_utf8(sample)), normalize_unicode(sample))

    def test_invalid_utf8_is_rejected_instead_of_replaced(self):
        with self.assertRaises(UnicodeDecodeError):
            decode_utf8(b"\xff\xfe")
        with self.assertRaises(UnicodeEncodeError):
            encode_utf8("\ud800")

    def test_utf8_bom_is_removed_only_at_decode_boundary(self):
        self.assertEqual(decode_utf8(b"\xef\xbb\xbf" + "বাংলা".encode("utf-8")), "বাংলা")
        self.assertEqual(encode_utf8("বাংলা"), "বাংলা".encode("utf-8"))

    def test_canonically_equivalent_bengali_and_devanagari_are_nfc(self):
        self.assertEqual(normalize_unicode("ক\u09be"), "কা")
        self.assertEqual(normalize_unicode("हिंदी"), "हिंदी")

    def test_script_runs_keep_marks_joiners_and_punctuation_with_script(self):
        value = "বাংলা ক্ষ, हिन्दी कि, ગુજરાતી"
        runs = script_runs(value)
        scripts = [run[2] for run in runs]
        self.assertEqual(scripts, ["Bengali", "Devanagari", "Gujarati"])
        for start, end, script in runs:
            self.assertLess(start, end)

    def test_script_runs_use_utf16_offsets_for_supplementary_characters(self):
        value = "😀 ᱥᱟᱱᱛᱟᱲᱤ বাংলা"
        runs = script_runs(value)
        ol_chiki = next(run for run in runs if run[2] == "OlChiki")
        bengali = next(run for run in runs if run[2] == "Bengali")
        self.assertEqual(ol_chiki[0], 2)
        self.assertEqual(bengali[0], ol_chiki[1])

    def test_every_registered_font_asset_exists(self):
        root = Path(__file__).resolve().parents[1]
        for script, filename in FONT_FILES.items():
            with self.subTest(script=script):
                self.assertTrue((root / "assets" / "fonts" / filename).is_file())

    def test_all_22_languages_have_valid_script_font_mapping(self):
        self.assertEqual(len(LANGUAGES), 22)
        for spec in LANGUAGES.values():
            self.assertIn(spec.primary_script, FONT_FILES)
            for script in spec.scripts:
                self.assertTrue(font_filename(script))

    def test_sanskrit_uses_tiro_devanagari_font(self):
        self.assertEqual(font_filename("Devanagari", language_code="sa"),
                         "TiroDevanagariSanskrit.ttf")


if __name__ == "__main__":
    unittest.main()
