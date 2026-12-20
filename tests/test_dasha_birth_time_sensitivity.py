"""Tests for Dasha birth-time sensitivity comparisons."""
import unittest
from datetime import datetime, timedelta, timezone
from core.dasha_sensitivity import compare_birth_time_sensitivity


class DashaBirthTimeSensitivityTests(unittest.TestCase):
    def test_comparison_reports_boundary_and_dasha_changes(self):
        birth = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)
        result = compare_birth_time_sensitivity([
            {"label": "earlier", "birth_utc": birth, "moon_sidereal_longitude": 13.32},
            {"label": "later", "birth_utc": birth + timedelta(minutes=5), "moon_sidereal_longitude": 13.34},
        ])
        comparison = result["comparisons_to_baseline"][0]
        self.assertTrue(comparison["nakshatra_changed"])
        self.assertTrue(comparison["birth_mahadasha_changed"])
        self.assertNotEqual(result["samples"][0]["first_mahadasha_end_utc"], result["samples"][1]["first_mahadasha_end_utc"])

    def test_same_nakshatra_reports_balance_shift(self):
        birth = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)
        result = compare_birth_time_sensitivity([
            {"label": "a", "birth_utc": birth, "moon_sidereal_longitude": 2.0},
            {"label": "b", "birth_utc": birth + timedelta(minutes=2), "moon_sidereal_longitude": 3.0},
        ])
        comparison = result["comparisons_to_baseline"][0]
        self.assertFalse(comparison["nakshatra_changed"])
        self.assertFalse(comparison["birth_mahadasha_changed"])
        self.assertNotEqual(comparison["birth_balance_change_years"], 0)

    def test_requires_two_unique_labelled_samples(self):
        birth = datetime(2000, 1, 1, tzinfo=timezone.utc)
        sample = {"label": "one", "birth_utc": birth, "moon_sidereal_longitude": 2.0}
        with self.assertRaises(ValueError):
            compare_birth_time_sensitivity([sample])
        with self.assertRaises(ValueError):
            compare_birth_time_sensitivity([sample, sample])

    def test_rejects_naive_time_and_invalid_longitude(self):
        with self.assertRaises(ValueError):
            compare_birth_time_sensitivity([
                {"label": "a", "birth_utc": datetime(2000, 1, 1), "moon_sidereal_longitude": 2.0},
                {"label": "b", "birth_utc": datetime(2000, 1, 2, tzinfo=timezone.utc), "moon_sidereal_longitude": 3.0},
            ])
        with self.assertRaises(ValueError):
            compare_birth_time_sensitivity([
                {"label": "a", "birth_utc": datetime(2000, 1, 1, tzinfo=timezone.utc), "moon_sidereal_longitude": 360},
                {"label": "b", "birth_utc": datetime(2000, 1, 2, tzinfo=timezone.utc), "moon_sidereal_longitude": 3.0},
            ])


if __name__ == "__main__":
    unittest.main()
