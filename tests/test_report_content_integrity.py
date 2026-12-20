import unittest
from core.report_content_integrity import inspect_report_sections, require_report_sections

class ReportContentIntegrityTests(unittest.TestCase):
    def test_required_sections_and_unicode_pass(self):
        self.assertTrue(require_report_sections({"summary": "বাংলা", "method": "Lahiri"}, ("summary", "method"))["ok"])
    def test_missing_and_replacement_character_are_reported(self):
        result = inspect_report_sections({"summary": "bad\ufffd"}, ("summary", "method"))
        self.assertIn("method", result["missing"])
        self.assertIn("summary", result["invalid_unicode"])
