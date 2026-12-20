import unittest
from pathlib import Path

from core.indic_languages import ALTERNATE_FONT_FILES, FONT_FILES, UI_FONT_FILES, font_for_text

ROOT = Path(__file__).resolve().parents[1] / "assets" / "fonts"


class UnicodeFontAssetTests(unittest.TestCase):
    def test_all_registered_fonts_are_bundled(self):
        filenames = set(FONT_FILES.values()) | set(UI_FONT_FILES.values())
        for choices in ALTERNATE_FONT_FILES.values():
            filenames.update(choices.values())
        for filename in sorted(filenames):
            with self.subTest(filename=filename):
                path = ROOT / filename
                self.assertTrue(path.is_file(), f"Missing bundled font: {path}")
                self.assertGreater(path.stat().st_size, 10_000)


    def test_all_scheduled_languages_have_primary_and_alternate_script_fonts(self):
        from core.indic_languages import LANGUAGES

        self.assertEqual(len(LANGUAGES), 22)
        for code, language in LANGUAGES.items():
            with self.subTest(language=code):
                self.assertEqual(language.code, code)
                self.assertIn(language.primary_script, language.scripts)
                for script in language.scripts:
                    self.assertIn(script, FONT_FILES)
                    self.assertTrue((ROOT / FONT_FILES[script]).is_file())

    def test_ui_font_assets_are_bundled_for_every_declared_ui_script(self):
        for script, filename in UI_FONT_FILES.items():
            with self.subTest(script=script):
                self.assertTrue((ROOT / filename).is_file())

    def test_sanskrit_uses_tiro_devanagari(self):
        self.assertEqual(font_for_text("ॐ गं गणपतये नमः", "sa"), "TiroDevanagariSanskrit.ttf")

    def test_bengali_document_default_remains_noto(self):
        self.assertEqual(font_for_text("বাংলা", "bn"), "NotoSansBengali.ttf")


if __name__ == "__main__":
    unittest.main()
