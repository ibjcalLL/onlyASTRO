import math
import unittest

from core.astro_engine import ascendant
from core.house_systems import placidus_house_cusps


class AscendantAndPlacidusTests(unittest.TestCase):
    def test_ascendant_rejects_invalid_date_and_coordinates(self):
        for value in (True, "2451545", float("nan"), float("inf"), 1.0):
            with self.subTest(value=value):
                with self.assertRaises((TypeError, ValueError)):
                    ascendant(value, 22.57, 88.36)
        for latitude in (True, "22.5", float("nan"), 90.0, -90.0):
            with self.subTest(latitude=latitude):
                with self.assertRaises((TypeError, ValueError)):
                    ascendant(2451545.0, latitude, 88.36)
        for longitude in (True, "88.36", float("nan"), 181.0, -181.0):
            with self.subTest(longitude=longitude):
                with self.assertRaises((TypeError, ValueError)):
                    ascendant(2451545.0, 22.57, longitude)

    def test_placidus_returns_twelve_finite_normalized_cusps(self):
        cusps = placidus_house_cusps(2451545.0, 22.57, 88.36)
        self.assertEqual(set(cusps), set(range(1, 13)))
        for value in cusps.values():
            self.assertTrue(math.isfinite(value))
            self.assertGreaterEqual(value, 0.0)
            self.assertLess(value, 360.0)

    def test_placidus_angles_are_opposite_in_pairs(self):
        cusps = placidus_house_cusps(2451545.0, 22.57, 88.36)
        for first, opposite in ((1, 7), (2, 8), (3, 9), (4, 10), (5, 11), (6, 12)):
            self.assertAlmostEqual((cusps[opposite] - cusps[first]) % 360.0, 180.0, places=7)

    def test_placidus_uses_same_ascendant_as_core(self):
        cusps = placidus_house_cusps(2451545.0, 22.57, 88.36)
        self.assertAlmostEqual(cusps[1], ascendant(2451545.0, 22.57, 88.36), places=10)

    def test_placidus_rejects_invalid_coordinates(self):
        for latitude, longitude in ((90.0, 0.0), (float("nan"), 0.0), (22.5, 181.0)):
            with self.subTest(latitude=latitude, longitude=longitude):
                with self.assertRaises((TypeError, ValueError)):
                    placidus_house_cusps(2451545.0, latitude, longitude)


if __name__ == "__main__":
    unittest.main()
