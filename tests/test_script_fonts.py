import unittest

from core.script_fonts import apply_script_fonts

class ScriptFontTests(unittest.TestCase):
    def test_bengali_and_devanagari_are_fonted_independently(self):
        rendered = apply_script_fonts("Sanskrit: ॐ नमः। বাংলা: ওঁ নমঃ। हिन्दी: नमः।")
        self.assertIn("[font=JyotiDevanagari]ॐ[/font]", rendered)
        self.assertIn("[font=JyotiDevanagari]नमः।[/font]", rendered)
        self.assertIn("[font=JyotiBengali]বাংলা[/font]", rendered)
        self.assertIn("[font=JyotiBengali]ওঁ[/font]", rendered)
        self.assertIn("[font=JyotiBengali]নমঃ[/font]", rendered)
        self.assertIn("[font=JyotiDevanagari]हिन्दी[/font]", rendered)
        self.assertIn("[font=JyotiDevanagari]नमः।[/font]", rendered)

    def test_existing_kivy_markup_is_preserved(self):
        rendered = apply_script_fonts("[b]বাংলা[/b] English")
        self.assertTrue(rendered.startswith("[b][font=JyotiBengali]বাংলা[/font][/b]"))
        self.assertTrue(rendered.endswith(" English"))

    def test_english_only_is_unchanged(self):
        self.assertEqual(apply_script_fonts("JyotiSangam report"), "JyotiSangam report")

if __name__ == "__main__":
    unittest.main()
