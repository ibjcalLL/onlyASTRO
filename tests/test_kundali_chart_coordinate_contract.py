import unittest
from core.kundali_chart_coordinate_contract import validate_chart_coordinates
class TestCoordinateContract(unittest.TestCase):
 def test_tropical(self): self.assertEqual(validate_chart_coordinates({"frame":"tropical","positions":{"Sun":361}})["positions"]["Sun"],1.0)
 def test_sidereal_requires_ayanamsa(self):
  with self.assertRaises(ValueError): validate_chart_coordinates({"frame":"sidereal","positions":{"Moon":12}})
 def test_mixed_frame_rejected(self):
  with self.assertRaises(ValueError): validate_chart_coordinates({"frame":"tropical","positions":{"Sun":1},"ayanamsa_degrees":24})
if __name__=="__main__":unittest.main()
