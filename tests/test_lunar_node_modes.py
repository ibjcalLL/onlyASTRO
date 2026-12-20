import math
import unittest

from core.precision_ephemeris import (
    mean_lunar_node_longitude,
    planetary_longitudes,
    terrestrial_julian_day,
    true_lunar_node_longitude,
)


class LunarNodeModeTests(unittest.TestCase):
    def test_mean_mode_remains_the_default_and_is_backward_compatible(self):
        for jd in (2433282.5, 2451545.0, 2460676.5):
            self.assertEqual(
                planetary_longitudes(jd)["Rahu"],
                planetary_longitudes(jd, node_mode="mean")["Rahu"],
            )
            self.assertAlmostEqual(
                planetary_longitudes(jd)["Rahu"],
                mean_lunar_node_longitude(jd),
                places=12,
            )

    def test_true_node_is_finite_and_normalized(self):
        for jd in (2433282.5, 2451545.0, 2460676.5):
            value = true_lunar_node_longitude(jd)
            self.assertTrue(math.isfinite(value))
            self.assertGreaterEqual(value, 0.0)
            self.assertLess(value, 360.0)

    def test_true_mode_uses_osculating_node_and_ketu_is_opposite(self):
        jd = 2451545.0
        mean = planetary_longitudes(jd, node_mode="mean")
        true = planetary_longitudes(jd, node_mode="true")
        self.assertNotAlmostEqual(mean["Rahu"], true["Rahu"], places=5)
        self.assertAlmostEqual((true["Ketu"] - true["Rahu"]) % 360.0, 180.0, places=9)

    def test_invalid_node_mode_is_rejected(self):
        with self.assertRaises(ValueError):
            planetary_longitudes(2451545.0, node_mode="approximate")

    def test_true_node_rejects_invalid_julian_day(self):
        for value in (True, "2451545", float("nan"), float("inf"), 1.0):
            with self.subTest(value=value):
                with self.assertRaises((TypeError, ValueError)):
                    true_lunar_node_longitude(value)


if __name__ == "__main__":
    unittest.main()
