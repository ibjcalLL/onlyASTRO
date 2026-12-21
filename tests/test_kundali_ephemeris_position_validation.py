import unittest
from core.kundali_ephemeris_position_validation import validate_ephemeris_positions
class TestEphemerisValidation(unittest.TestCase):
 def test_normalizes(self): self.assertEqual(validate_ephemeris_positions({"Moon":{"longitude":361,"latitude":-2}})["Moon"],{"longitude":1.0,"latitude":-2.0})
 def test_coverage(self):
  with self.assertRaises(ValueError): validate_ephemeris_positions({"Sun":1},["Sun","Moon"])
 def test_bad_latitude(self):
  with self.assertRaises(ValueError): validate_ephemeris_positions({"Moon":{"longitude":1,"latitude":91}})
if __name__=="__main__":unittest.main()
