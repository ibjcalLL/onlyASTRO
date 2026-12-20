import unittest
from core.kundali_time_scale_audit import validate_round_trip
class TimeScaleAuditTests(unittest.TestCase):
 def test_close_round_trip_passes(self): self.assertTrue(validate_round_trip(2460000,2460000+0.5/86400)["ok"])
 def test_large_error_fails(self): self.assertFalse(validate_round_trip(2460000,2460000+10/86400,2)["ok"])
