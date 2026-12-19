import unittest

from core.script_fonts import apply_script_fonts

class ScriptFontTests(unittest.TestCase):
    def test_bengali_and_devanagari_are_fonted_independently(self):
        rendered = apply_script_fonts("Sanskrit: ॐ नमः। বাংলা: ওঁ নমঃ। हिन्दी: नमः।")
        self.assertIn("[font=JyotiDevanagari]ॐ नमः।[/font]", rendered)
        self.assertIn("[font=JyotiDevanagari]नमः।[/font]", rendered)
        self.assertIn("[font=JyotiBengali]বাংলা[/font]", rendered)
        self.assertIn("[font=JyotiBengali]ওঁ নমঃ[/font]", rendered)
        self.assertIn("[font=JyotiBengali]ওঁ নমঃ[/font]", rendered)
        self.assertIn("हिन्दी", rendered)
        self.assertIn("[font=JyotiDevanagari]", rendered)
        self.assertIn("[font=JyotiDevanagari]नमः।[/font]", rendered)

    def test_existing_kivy_markup_is_preserved(self):
        rendered = apply_script_fonts("[b]বাংলা[/b] English")
        self.assertTrue(rendered.startswith("[b][font=JyotiBengali]বাংলা[/font][/b]"))
        self.assertTrue(rendered.endswith(" English"))

    def test_indic_combining_sequences_are_normalized_and_kept_in_script_font_runs(self):
        rendered = apply_script_fonts("हिंदी • বাংলা • ॐ गं गणपतये नमः • ওঁ গং গণপতয়ে নমঃ")
        self.assertIn("[font=JyotiDevanagari]हिंदी[/font]", rendered)
        self.assertIn("[font=JyotiDevanagari]ॐ गं गणपतये नमः[/font]", rendered)
        self.assertIn("[font=JyotiBengali]বাংলা[/font]", rendered)
        self.assertIn("[font=JyotiBengali]ওঁ গং গণপতয়ে নমঃ[/font]", rendered)

    def test_scheduled_language_scripts_use_their_noto_families(self):
        samples = {
            "Arabic": ("اردو", "JyotiArabic"),
            "Gujarati": ("ગુજરાતી", "JyotiGujarati"),
            "Gurmukhi": ("ਪੰਜਾਬੀ", "JyotiGurmukhi"),
            "Kannada": ("ಕನ್ನಡ", "JyotiKannada"),
            "Malayalam": ("മലയാളം", "JyotiMalayalam"),
            "MeeteiMayek": ("ꯃꯤꯇꯩ", "JyotiMeeteiMayek"),
            "OlChiki": ("ᱥᱟᱱᱛᱟᱲᱤ", "JyotiOlChiki"),
            "Oriya": ("ଓଡ଼ିଆ", "JyotiOriya"),
            "Tamil": ("தமிழ்", "JyotiTamil"),
            "Telugu": ("తెలుగు", "JyotiTelugu"),
        }
        for sample, family in samples.values():
            with self.subTest(family=family):
                self.assertIn("[font=" + family + "]" + sample + "[/font]",
                              apply_script_fonts(sample))

    def test_english_only_is_unchanged(self):
        self.assertEqual(apply_script_fonts("JyotiSangam report"), "JyotiSangam report")

if __name__ == "__main__":
    unittest.main()
