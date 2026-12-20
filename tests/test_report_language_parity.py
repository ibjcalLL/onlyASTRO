import unittest
from core.report_language_parity import audit_language_parity

class LanguageParityTests(unittest.TestCase):
    def test_complete_three_language_dictionary_passes(self):
        result = audit_language_parity({x: {"title": "Title", "summary": "Summary"} for x in ("en", "bn", "hi")})
        self.assertTrue(result["ok"])
    def test_missing_and_blank_translations_are_reported(self):
        result = audit_language_parity({"en": {"title": "Title", "summary": "Summary"}, "bn": {"title": "শিরোনাম", "summary": ""}, "hi": {"title": "शीर्षक"}})
        self.assertFalse(result["ok"])
        self.assertIn("summary", result["empty_values"]["bn"])
        self.assertIn("summary", result["missing_keys"]["hi"])
