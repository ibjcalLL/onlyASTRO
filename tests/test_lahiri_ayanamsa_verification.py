"""Regression checks for the mean Lahiri IENA ayanamsha polynomial.

Reference values are transcribed from the Swiss Ephemeris documentation's
discussion of the Indian Ephemeris and Nautical Almanac Formula 2. They are
mean-ayanamsha polynomial comparisons, not true-ayanamsha/nutation fixtures.
"""
import math
import unittest

from core.astro_engine import ayanamsa


# (Julian Ephemeris Day, published mean Lahiri value in decimal degrees).
# Source epochs and values: Swiss Ephemeris documentation, Appendix on Lahiri
# ayanamsha; 1950, 1973 and 1974 Besselian epochs.
PUBLISHED_MEAN_REFERENCES = (
    (2433282.42345905, 23.1585533205),
    (2441682.99403101, 23.4797232708),
    (2442048.23622979, 23.4936879217),
)


class LahiriAyanamsaVerificationTests(unittest.TestCase):
    def test_matches_published_mean_lahiri_reference_values(self):
        for jd, expected_degrees in PUBLISHED_MEAN_REFERENCES:
            with self.subTest(julian_day=jd):
                actual = ayanamsa(jd)
                # Published values are rounded to 10 decimal degrees.
                self.assertLessEqual(
                    abs(actual - expected_degrees) * 3600.0,
                    0.0001,
                    msg=f"JD {jd}: got {actual:.12f}°, expected {expected_degrees:.10f}°",
                )

    def test_j2000_mean_value_is_reproducible(self):
        # Independent evaluation of the documented Formula 2 constants.
        t = (2451545.0 - 2415020.0) / 36525.0
        expected_arcseconds = 22 * 3600 + 27 * 60 + 37.65 + 5025.75 * t + 1.11 * t * t
        self.assertAlmostEqual(ayanamsa(2451545.0), expected_arcseconds / 3600.0, places=12)

    def test_result_is_finite_and_in_degrees(self):
        for jd in (2415020.0, 2451545.0, 2461041.5, 2488070.0):
            with self.subTest(julian_day=jd):
                value = ayanamsa(jd)
                self.assertTrue(math.isfinite(value))
                self.assertGreater(value, 0.0)
                self.assertLess(value, 360.0)

    def test_rejects_boolean_non_numeric_non_finite_and_out_of_range_inputs(self):
        for value in (True, False, "2451545.0", None):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    ayanamsa(value)
        for value in (float("nan"), float("inf"), float("-inf"), 1.0, 4_000_001.0):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    ayanamsa(value)


if __name__ == "__main__":
    unittest.main()
