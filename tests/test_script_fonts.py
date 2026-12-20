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

    def test_punctuation_and_spaces_stay_with_the_indic_run(self):
        rendered = apply_script_fonts("বাংলা, हिन्दी।")
        self.assertIn("[font=JyotiBengali]বাংলা[/font], ", rendered)
        self.assertIn("[font=JyotiDevanagari]हिन्दी।[/font]", rendered)

    def test_combining_marks_and_joiners_stay_with_their_script(self):
        mark = chr(0x20DD)
        joiner = chr(0x200D)
        rendered = apply_script_fonts("বাংলা" + mark + " क्" + joiner + "ष")
        bengali_start = rendered.index("[font=JyotiBengali]")
        bengali_end = rendered.index("[/font]", bengali_start)
        bengali_run = rendered[bengali_start:bengali_end]
        self.assertIn(mark, bengali_run)

        devanagari_start = rendered.index("[font=JyotiDevanagari]")
        devanagari_end = rendered.index("[/font]", devanagari_start)
        devanagari_run = rendered[devanagari_start:devanagari_end]
        self.assertIn("क्", devanagari_run)
        self.assertIn(joiner, devanagari_run)
        self.assertIn("ष", devanagari_run)

    def test_english_only_is_unchanged(self):
        self.assertEqual(apply_script_fonts("JyotiSangam report"), "JyotiSangam report")

if __name__ == "__main__":
    unittest.main()
