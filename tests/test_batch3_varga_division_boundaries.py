import unittest
from core.divisional_charts import SIGNS, divisional_sign

class VargaDivisionBoundaryTests(unittest.TestCase):
    def test_longitude_wraps_at_full_circle(self):
        self.assertEqual(divisional_sign(360.0,1),divisional_sign(0.0,1))
    def test_supported_divisions_return_valid_sign_indexes(self):
        for division in (1,2,3,4,7,9,10,12,16,20,24,27,30,40,45,60):
            with self.subTest(division=division):
                self.assertIn(divisional_sign(359.999, division), SIGNS)
    def test_unsupported_division_is_rejected(self):
        with self.assertRaises(ValueError): divisional_sign(10.0,8)
    def test_non_finite_longitude_is_rejected(self):
        with self.assertRaises(ValueError): divisional_sign(float("nan"),9)

if __name__=="__main__": unittest.main()
