"""Tests for the 22-language Unicode and Indic script registry."""
import unittest

from core.indic_languages import LANGUAGES, FONT_FILES, detect_scripts, font_for_text, script_runs


class IndicLanguageRegistryTests(unittest.TestCase):
    def test_registry_contains_all_22_scheduled_languages(self):
        self.assertEqual(len(LANGUAGES), 22)
        self.assertEqual(len({item.english_name for item in LANGUAGES.values()}), 22)

    def test_every_language_maps_to_a_bundled_font_family(self):
        for spec in LANGUAGES.values():
            self.assertIn(spec.primary_script, FONT_FILES)
            for script in spec.scripts:
                self.assertIn(script, FONT_FILES)

    def test_script_detection_covers_major_indic_scripts(self):
        samples = {
            "Bengali": "বাংলা",
            "Devanagari": "हिन्दी",
            "Gujarati": "ગુજરાતી",
            "Gurmukhi": "ਪੰਜਾਬੀ",
            "Kannada": "ಕನ್ನಡ",
            "Malayalam": "മലയാളം",
            "MeeteiMayek": "ꯃꯤꯇꯩ",
            "OlChiki": "ᱥᱟᱱᱛᱟᱲᱤ",
            "Oriya": "ଓଡ଼ିଆ",
            "Tamil": "தமிழ்",
            "Telugu": "తెలుగు",
            "Arabic": "اردو",
        }
        for expected, sample in samples.items():
            self.assertIn(expected, detect_scripts(sample), sample)

    def test_sanskrit_uses_its_dedicated_devanagari_serif_face(self):
        self.assertEqual(font_for_text("संस्कृतम्", "sa"), FONT_FILES["Sanskrit"])

    def test_plain_latin_uses_noto_sans(self):
        self.assertEqual(font_for_text("JyotiSangam"), FONT_FILES["Latin"])

    def test_script_runs_keep_combining_marks_with_their_script(self):
        text = "বাংলা संस्कृत"
        runs = script_runs(text)
        self.assertEqual([item[2] for item in runs], ["Bengali", "Devanagari"])
        self.assertEqual(text[runs[0][0]:runs[0][1]], "বাংলা")
        self.assertEqual(text[runs[1][0]:runs[1][1]], "संस्कृत")


if __name__ == "__main__":
    unittest.main()
