import unittest
from core.report_unicode_preflight import inspect_unicode_text
class UnicodePreflightTests(unittest.TestCase):
 def test_indic_scripts_detected(self):
  self.assertEqual(inspect_unicode_text("বাংলা हिन्दी")["scripts"],["Bengali","Devanagari"])
 def test_bad_unicode_rejected(self):
  self.assertFalse(inspect_unicode_text("bad\ufffd\x01")["ok"])
