import unittest
from core.precision_ephemeris import _validated_julian_day, _normalize_longitude

class PrecisionEphemerisBoundaryTests(unittest.TestCase):
    def test_julian_day_accepts_supported_finite_value(self):
        self.assertEqual(_validated_julian_day(2451545.0),2451545.0)
    def test_julian_day_rejects_boolean_and_non_finite_values(self):
        for value in (True,float("nan"),float("inf")):
            with self.subTest(value=value):
                with self.assertRaises((TypeError,ValueError)): _validated_julian_day(value)
    def test_julian_day_rejects_out_of_range_value(self):
        with self.assertRaises(ValueError): _validated_julian_day(999999.0)
    def test_longitude_normalizes_to_zero_to_360(self):
        self.assertAlmostEqual(_normalize_longitude(361.25),1.25)
        self.assertAlmostEqual(_normalize_longitude(-1.0),359.0)
    def test_non_finite_longitude_is_rejected(self):
        with self.assertRaises(ArithmeticError): _normalize_longitude(float("nan"))

if __name__=="__main__": unittest.main()
