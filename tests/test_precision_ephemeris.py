import math
import unittest

from core.precision_ephemeris import (
    mean_lunar_node_longitude,
    planetary_longitudes,
)


class PrecisionEphemerisTests(unittest.TestCase):
    def test_returns_geocentric_positions_for_planets_and_lunar_nodes(self):
        # J2000.0, a standard astronomical epoch.
        positions = planetary_longitudes(2451545.0)
        expected = {
            "Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter",
            "Saturn", "Uranus", "Neptune", "Pluto", "Rahu", "Ketu",
        }
        self.assertEqual(set(positions), expected)
        for value in positions.values():
            self.assertTrue(math.isfinite(value))
            self.assertGreaterEqual(value, 0.0)
            self.assertLess(value, 360.0)

    def test_mean_lunar_nodes_are_opposite(self):
        for jd in (2415020.0, 2451545.0, 2488070.0):
            rahu = mean_lunar_node_longitude(jd)
            positions = planetary_longitudes(jd)
            self.assertAlmostEqual(
                (positions["Ketu"] - rahu) % 360.0, 180.0, places=9
            )

    def test_invalid_julian_day_is_rejected(self):
        with self.assertRaises(ValueError):
            planetary_longitudes(1.0)


if __name__ == "__main__":
    unittest.main()
