import unittest
from datetime import datetime, timedelta, timezone

from core.kundali_dasha_period_validation import validate_dasha_periods

UTC = timezone.utc
T0 = datetime(2026, 1, 1, tzinfo=UTC)


class DashaPeriodValidationTests(unittest.TestCase):
    def test_contiguous_periods_pass(self):
        result = validate_dasha_periods([
            {"lord": "Ketu", "start": T0, "end": T0 + timedelta(days=7)},
            {"lord": "Venus", "start": T0 + timedelta(days=7), "end": T0 + timedelta(days=27)},
        ])
        self.assertEqual(result["status"], "valid")
        self.assertTrue(result["contiguous"])

    def test_gap_and_overlap_are_rejected(self):
        with self.assertRaises(ValueError):
            validate_dasha_periods([
                {"lord": "Ketu", "start": T0, "end": T0 + timedelta(days=2)},
                {"lord": "Venus", "start": T0 + timedelta(days=3), "end": T0 + timedelta(days=4)},
            ])
        with self.assertRaises(ValueError):
            validate_dasha_periods([
                {"lord": "Ketu", "start": T0, "end": T0 + timedelta(days=3)},
                {"lord": "Venus", "start": T0 + timedelta(days=2), "end": T0 + timedelta(days=4)},
            ])

    def test_naive_datetime_and_unknown_lord_rejected(self):
        with self.assertRaises(ValueError):
            validate_dasha_periods([{"lord": "Ketu", "start": datetime(2026,1,1), "end": T0}])
        with self.assertRaises(ValueError):
            validate_dasha_periods([{"lord": "Pluto", "start": T0, "end": T0 + timedelta(days=1)}])

    def test_non_positive_duration_rejected(self):
        with self.assertRaises(ValueError):
            validate_dasha_periods([{"lord": "Ketu", "start": T0, "end": T0}])


if __name__ == "__main__":
    unittest.main()
