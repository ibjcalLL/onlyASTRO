import unittest
from datetime import datetime,timezone,timedelta
from core.kundali_input_validation import validate_chart_inputs
class KundaliInputTests(unittest.TestCase):
 def test_valid_utc_and_coordinates(self):
  r=validate_chart_inputs(datetime(2027,1,1,tzinfo=timezone.utc),22.57,88.36); self.assertEqual(r["longitude"],88.36)
 def test_naive_time_and_out_of_range_coordinates_fail(self):
  with self.assertRaises(ValueError): validate_chart_inputs(datetime(2027,1,1),22.5,88)
  with self.assertRaises(ValueError): validate_chart_inputs(datetime(2027,1,1,tzinfo=timezone.utc),91,181)
 def test_non_utc_offset_rejected(self):
  with self.assertRaises(ValueError): validate_chart_inputs(datetime(2027,1,1,tzinfo=timezone(timedelta(hours=5,minutes=30))),22,88)
