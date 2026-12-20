import math
import unittest

from core.precision_ephemeris import (
    mean_lunar_node_longitude,
    planetary_longitudes,
    terrestrial_julian_day,
)


# Independent Swiss Ephemeris monthly tables: geocentric tropical longitudes
# at 0h UT, rounded by the source to the nearest arcminute.
# January 1950: https://swissephemeris.com/ephemeris/1950/january
# January 1975: https://swissephemeris.com/ephemeris/1975/january
# January 2000: https://swissephemeris.com/ephemeris/2000/january
# January 2025: https://swissephemeris.com/ephemeris/2025/january
# Values are decimal ecliptic degrees; the 0.08-degree tolerance allows for
# source rounding and the documented ~1-arcminute Astronomy Engine accuracy.
REFERENCE_EPOCHS = {
    2433282.5: {
        "Sun": 280.0047222,
        "Moon": 61.4000000,
        "Mercury": 299.4333333,
        "Venus": 316.9666667,
        "Mars": 182.2000000,
        "Jupiter": 306.5000000,
        "Saturn": 169.4333333,
        "Uranus": 92.6666667,
        "Neptune": 197.2500000,
        "Pluto": 137.7833333,
        "Rahu": 12.1000000,
    },
    2442413.5: {
        "Sun": 279.9344444,
        "Moon": 139.1833333,
        "Mercury": 287.0333333,
        "Venus": 293.3666667,
        "Mars": 254.9500000,
        "Jupiter": 343.3000000,
        "Saturn": 105.8666667,
        "Uranus": 211.8666667,
        "Neptune": 250.4333333,
        "Pluto": 189.2166667,
        "Rahu": 248.5833333,
    },
    2451544.5: {
        "Sun": 279.8591667,
        "Moon": 217.2833333,
        "Mercury": 271.1000000,
        "Venus": 240.9500000,
        "Mars": 327.5666667,
        "Jupiter": 25.2166667,
        "Saturn": 40.4000000,
        "Uranus": 314.7833333,
        "Neptune": 303.1666667,
        "Pluto": 251.4333333,
        "Rahu": 125.0666667,
    },
    2460676.5: {
        "Sun": 280.8136111,
        "Moon": 293.9000000,
        "Mercury": 259.8666667,
        "Venus": 327.7000000,
        "Mars": 121.9166667,
        "Jupiter": 73.2000000,
        "Saturn": 344.5166667,
        "Uranus": 53.6333333,
        "Neptune": 357.2833333,
        "Pluto": 301.0500000,
        "Rahu": 1.4833333,
    },
}


def angular_difference(first, second):
    """Smallest absolute angular difference in degrees."""
    return abs((float(first) - float(second) + 180.0) % 360.0 - 180.0)


class PrecisionEphemerisTests(unittest.TestCase):
    def test_longitude_normalizer_rejects_non_finite_results(self):
        from core.precision_ephemeris import _normalize_longitude
        self.assertAlmostEqual(_normalize_longitude(361.5), 1.5)
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                with self.assertRaises(ArithmeticError):
                    _normalize_longitude(value, "Mars")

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

    def test_geocentric_longitudes_match_independent_historical_references(self):
        for jd, expected_positions in REFERENCE_EPOCHS.items():
            with self.subTest(julian_day=jd):
                actual = planetary_longitudes(jd)
                for body, expected in expected_positions.items():
                    with self.subTest(body=body):
                        self.assertLessEqual(
                            angular_difference(actual[body], expected),
                            0.08,
                            msg=(
                                f"{body} at JD {jd}: got {actual[body]:.6f}°, "
                                f"reference {expected:.6f}°"
                            ),
                        )

    def test_mean_lunar_nodes_are_opposite(self):
        for jd in (2415020.0, 2451545.0, 2488070.0):
            rahu = mean_lunar_node_longitude(jd)
            positions = planetary_longitudes(jd)
            self.assertAlmostEqual(
                (positions["Ketu"] - rahu) % 360.0, 180.0, places=9
            )

    def test_invalid_julian_day_is_rejected_consistently_by_all_public_helpers(self):
        helpers = (
            planetary_longitudes,
            mean_lunar_node_longitude,
            terrestrial_julian_day,
        )
        for helper in helpers:
            for value in (float("nan"), float("inf"), float("-inf"), 1.0, 4_000_001.0):
                with self.subTest(helper=helper.__name__, value=value):
                    with self.assertRaises(ValueError):
                        helper(value)
            for value in (True, False, "2451545.0", None):
                with self.subTest(helper=helper.__name__, value=value):
                    with self.assertRaises(TypeError):
                        helper(value)

    def test_terrestrial_julian_day_is_finite_and_after_utc_at_j2000(self):
        utc_jd = 2451545.0
        tt_jd = terrestrial_julian_day(utc_jd)
        self.assertTrue(math.isfinite(tt_jd))
        self.assertGreater(tt_jd, utc_jd)
        self.assertLess(tt_jd - utc_jd, 1.0)


if __name__ == "__main__":
    unittest.main()
