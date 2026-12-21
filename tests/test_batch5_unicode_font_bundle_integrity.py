import unittest
from pathlib import Path
from core.indic_languages import FONT_FILES, UI_FONT_FILES

ROOT=Path(__file__).resolve().parents[1]/"assets"/"fonts"

class UnicodeFontBundleIntegrityTests(unittest.TestCase):
    def test_declared_primary_and_ui_fonts_exist_and_are_nonempty(self):
        for filename in set(FONT_FILES.values())|set(UI_FONT_FILES.values()):
            with self.subTest(filename=filename):
                path=ROOT/filename
                self.assertTrue(path.is_file())
                self.assertGreater(path.stat().st_size,1000)

if __name__=="__main__": unittest.main()
