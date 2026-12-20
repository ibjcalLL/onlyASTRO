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

    def test_sanskrit_uses_tiro_devanagari(self):
        self.assertEqual(font_for_text("ॐ गं गणपतये नमः", "sa"), "TiroDevanagariSanskrit.ttf")

    def test_bengali_document_default_remains_noto(self):
        self.assertEqual(font_for_text("বাংলা", "bn"), "NotoSansBengali.ttf")


if __name__ == "__main__":
    unittest.main()
