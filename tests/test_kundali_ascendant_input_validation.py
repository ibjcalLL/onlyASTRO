"""Regression tests for ascendant coordinate validation."""
import unittest
from core.astro_engine import ascendant


class AscendantInputValidationTests(unittest.TestCase):
    JD = 2451545.0

    def test_valid_coordinate_returns_normalized_longitude(self):
        value = ascendant(self.JD, 22.5726, 88.3639)
        self.assertGreaterEqual(value, 0.0)
        self.assertLess(value, 360.0)

    def test_poles_and_out_of_range_longitude_are_rejected(self):
        for latitude in (-90.0, 90.0):
            with self.assertRaises(ValueError):
                ascendant(self.JD, latitude, 0.0)
        with self.assertRaises(ValueError):
            ascendant(self.JD, 0.0, 180.1)

    def test_non_finite_or_boolean_coordinates_are_rejected(self):
        with self.assertRaises(ValueError):
            ascendant(self.JD, float("nan"), 0.0)
        with self.assertRaises(TypeError):
            ascendant(self.JD, True, 0.0)


if __name__ == "__main__":
    unittest.main()
