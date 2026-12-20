import unittest
from datetime import date
from core.report_forecast_coverage import validate_month_keys, month_key

class ForecastCoverageTests(unittest.TestCase):
    def test_two_year_horizon_is_exact_and_ordered(self):
        keys = [f"{y:04d}-{m:02d}" for y in (2027, 2028) for m in range(1, 13)]
        self.assertEqual(len(validate_month_keys(keys, 2027, 2)), 24)
    def test_missing_duplicate_and_unexpected_months_fail(self):
        with self.assertRaises(ValueError):
            validate_month_keys(["2027-01", "2027-03"], 2027, 1)
    def test_month_key_normalizes_date_and_rejects_invalid(self):
        self.assertEqual(month_key(date(2027, 2, 1)), "2027-02")
        with self.assertRaises(ValueError):
            month_key("2027-13")
