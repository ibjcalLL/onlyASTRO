import unittest
from core.report_accessibility import build_accessible_text

class AccessibleReportTextTests(unittest.TestCase):
    def test_accessible_text_includes_title_language_and_report(self):
        result=build_accessible_text("Summary\nDetails",{"title":"Forecast","name":"A"},"bn")
        self.assertIn("Forecast",result); self.assertIn("Language: bn",result)
        self.assertIn("Summary",result); self.assertIn("name: A",result)
    def test_empty_report_has_readable_fallback(self):
        result=build_accessible_text("   ")
        self.assertIn("Report content is unavailable.",result)
    def test_non_text_report_is_rejected(self):
        with self.assertRaises(TypeError): build_accessible_text(None)
    def test_empty_language_is_rejected(self):
        with self.assertRaises(ValueError): build_accessible_text("text",language=" ")

if __name__=="__main__": unittest.main()
