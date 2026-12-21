import unittest

from core.kundali_time_scale_audit import assert_julian_day, validate_round_trip


class TimeScaleAuditTests(unittest.TestCase):
    def test_valid_julian_day_is_normalized_to_float(self):
        self.assertEqual(assert_julian_day(2_460_000), 2_460_000.0)

    def test_rejects_boolean_non_finite_and_non_julian_values(self):
        for value in (True, float("nan"), float("inf"), 999_999):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    assert_julian_day(value)

    def test_close_round_trip_passes(self):
        result = validate_round_trip(2_460_000, 2_460_000 + 0.5 / 86_400)
        self.assertTrue(result["ok"])
        self.assertLessEqual(result["error_seconds"], 2.0)

    def test_large_round_trip_error_fails(self):
        result = validate_round_trip(2_460_000, 2_460_000 + 10 / 86_400, 2)
        self.assertFalse(result["ok"])
        self.assertAlmostEqual(result["error_seconds"], 10.0, places=4)

    def test_zero_tolerance_requires_exact_round_trip(self):
        self.assertTrue(validate_round_trip(2_460_000, 2_460_000, 0)["ok"])
        self.assertFalse(
            validate_round_trip(2_460_000, 2_460_000 + 1 / 86_400, 0)["ok"]
        )

    def test_invalid_tolerances_are_rejected(self):
        for tolerance in (True, -1, float("nan"), float("inf")):
            with self.subTest(tolerance=tolerance):
                with self.assertRaises(ValueError):
                    validate_round_trip(2_460_000, 2_460_000, tolerance)


if __name__ == "__main__":
    unittest.main()
