import unittest
from core.kundali_longitude_audit import normalize_longitude,zodiac_sign_index
class LongitudeAuditTests(unittest.TestCase):
 def test_wraparound_and_sign_edges(self):
  self.assertEqual(normalize_longitude(360),0); self.assertEqual(normalize_longitude(-1),359); self.assertEqual(zodiac_sign_index(30),1)
 def test_nan_and_infinity_rejected(self):
  for x in (float("nan"),float("inf"),True):
   with self.assertRaises(ValueError): normalize_longitude(x)
