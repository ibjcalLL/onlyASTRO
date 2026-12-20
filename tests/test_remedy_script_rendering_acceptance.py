import unittest
from pathlib import Path
from core.remedy_catalog import MANTRAS
class RemedyScriptRenderingAcceptanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.source = Path("main.py").read_text(encoding="utf-8")
    def test_android_script_widget_has_desktop_fallback(self):
        self.assertIn("def _welcome_script_widget", self.source)
        self.assertIn("desktop fallback", self.source)
    def test_mantra_card_uses_required_script_fields(self):
        for key in ("sanskrit", "bengali", "roman"):
            self.assertIn(key, self.source)
            self.assertTrue(all(entry.get(key, "").strip() for entry in MANTRAS))
if __name__ == "__main__": unittest.main()
