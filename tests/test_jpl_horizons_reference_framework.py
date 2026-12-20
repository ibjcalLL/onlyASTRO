import unittest

from core.ephemeris_validation import (
    angular_difference_degrees,
    compare_longitude,
    compare_reference_set,
    validate_reference_case,
)


class JplHorizonsReferenceFrameworkTests(unittest.TestCase):
    def setUp(self):
        self.case = {
            "body": "Mars",
            "julian_day": 2460676.5,
            "longitude_deg": 121.9166667,
            "tolerance_arcsec": 60.0,
            "source": "JPL Horizons",
            "query_id": "archived-query-id-required-in-real-fixture",
            "centre": "500@399",
            "reference_frame": "ICRF",
            "quantity": "apparent geocentric ecliptic longitude",
        }

    def test_angular_difference_wraps_at_zero_degrees(self):
        self.assertAlmostEqual(angular_difference_degrees(359.9, 0.1), 0.2)

    def test_reference_case_requires_numeric_finite_values(self):
        self.assertIs(validate_reference_case(self.case), self.case)
        for field in ("julian_day", "longitude_deg", "tolerance_arcsec"):
            for value in (True, float("nan"), float("inf"), "bad"):
                invalid = dict(self.case, **{field: value})
                with self.subTest(field=field, value=value):
                    with self.assertRaises((TypeError, ValueError)):
                        validate_reference_case(invalid)

    def test_comparison_reports_arcsecond_error_and_tolerance(self):
        result = compare_longitude(121.9166667, self.case)
        self.assertEqual(result["body"], "Mars")
        self.assertTrue(result["passed"])
        self.assertAlmostEqual(result["difference_arcsec"], 0.0)

    def test_comparison_fails_when_tolerance_is_exceeded(self):
        result = compare_longitude(122.0, self.case)
        self.assertFalse(result["passed"])
        self.assertGreater(result["difference_arcsec"], 60.0)

    def test_reference_set_requires_every_requested_body(self):
        results = compare_reference_set({"Mars": 121.9166667}, [self.case])
        self.assertEqual(len(results), 1)
        with self.assertRaises(KeyError):
            compare_reference_set({}, [self.case])

    def test_longitude_and_tolerance_ranges_are_checked(self):
        for field, value in (("longitude_deg", 360.0), ("longitude_deg", -0.1),
                             ("tolerance_arcsec", 0.0)):
            with self.subTest(field=field, value=value):
                with self.assertRaises(ValueError):
                    validate_reference_case(dict(self.case, **{field: value}))


if __name__ == "__main__":
    unittest.main()
