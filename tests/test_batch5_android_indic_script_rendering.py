import unittest
from core.android_text_renderer import script_font_runs

class AndroidIndicScriptRenderingTests(unittest.TestCase):
    def test_bengali_run_is_detected(self):
        runs=script_font_runs("বাংলা")
        self.assertTrue(runs)
        self.assertTrue(any("HindSiliguri" in item[2] or item[2].endswith(".ttf") for item in runs))
    def test_mixed_script_text_produces_runs(self):
        runs=script_font_runs("বাংলা English हिन्दी")
        self.assertGreaterEqual(len(runs),2)
    def test_empty_text_has_no_script_runs(self):
        self.assertEqual(script_font_runs(""),())

if __name__=="__main__": unittest.main()
