import unittest
from core.report_history_privacy import sanitize_history_value,history_is_sanitized
class HistoryPrivacyTests(unittest.TestCase):
 def test_nested_sensitive_fields_removed(self):
  clean=sanitize_history_value({"title":"Forecast","profile":{"birthplace":"Kolkata","name":"A"},"items":[{"token":"secret","year":2027}]})
  self.assertTrue(history_is_sanitized(clean)); self.assertNotIn("birthplace",clean["profile"]); self.assertNotIn("token",clean["items"][0])
 def test_safe_values_preserved(self):
  self.assertEqual(sanitize_history_value({"title":"Forecast"}),{"title":"Forecast"})
