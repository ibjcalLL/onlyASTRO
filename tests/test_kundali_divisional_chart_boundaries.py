"""Boundary regression tests for supported divisional sign mappings."""
import unittest

from core.divisional_charts import (
    SIGNS,
    calculate_divisional_charts,
    divisional_sign,
)

SUPPORTED = (1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60)


class DivisionalChartBoundaryTests(unittest.TestCase):
    def test_all_supported_divisions_return_valid_signs(self):
        for division in SUPPORTED:
            for longitude in (0.0, 29.999999, 30.0, 359.999999, 360.0):
                self.assertIn(divisional_sign(longitude, division), SIGNS)

    def test_longitude_wraparound_is_equivalent(self):
        for division in SUPPORTED:
            self.assertEqual(divisional_sign(-0.25, division),
                             divisional_sign(359.75, division))
            self.assertEqual(divisional_sign(360.0, division),
                             divisional_sign(0.0, division))

    def test_ascendant_uses_same_mapping_as_planets(self):
        positions = {"Sun": 12.5, "Moon": 213.25}
        result = calculate_divisional_charts(
            positions, divisions=SUPPORTED, ascendant_longitude=12.5
        )
        for division in SUPPORTED:
            key = f"D{division}"
            self.assertEqual(result["charts"][key]["Sun"], result["ascendant_charts"][key])

    def test_duplicate_or_unsupported_divisions_are_rejected(self):
        with self.assertRaises(ValueError):
            calculate_divisional_charts({"Sun": 12.0}, divisions=(1, 1))
        with self.assertRaises(ValueError):
            calculate_divisional_charts({"Sun": 12.0}, divisions=(5,))

    def test_non_finite_longitude_is_rejected(self):
        with self.assertRaises(ValueError):
            divisional_sign(float("nan"), 9)


if __name__ == "__main__":
    unittest.main()
