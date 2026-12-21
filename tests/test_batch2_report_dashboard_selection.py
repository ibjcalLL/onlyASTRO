import unittest

from core.report_workflow import REPORT_TYPES, FORECAST_PERIODS, resolve_report_workflow


class ReportDashboardSelectionTests(unittest.TestCase):
    def test_dashboard_exposes_all_nine_report_types(self):
        self.assertEqual(len(REPORT_TYPES), 9)
        self.assertEqual(REPORT_TYPES[0], "Overall Prediction")
        self.assertEqual(REPORT_TYPES[-1], "Traditional Remedies & Guidance")

    def test_forecast_periods_map_to_expected_scope(self):
        expected = ((1, "yearly"), (1, "monthly"), (5, "yearly"), (5, "monthly"))
        for period, scope in zip(FORECAST_PERIODS, expected):
            with self.subTest(period=period):
                result = resolve_report_workflow("Forecast Period Specific", period, 2027)
                self.assertEqual((result["forecast_years"], result["forecast_period"]), scope)
                self.assertEqual(result["forecast_year"], 2027)
                self.assertTrue(result["forecast_scope"])

    def test_non_forecast_selection_does_not_enable_forecast_scope(self):
        for choice in REPORT_TYPES:
            if choice == "Forecast Period Specific":
                continue
            with self.subTest(choice=choice):
                result = resolve_report_workflow(choice, current_year=2027)
                self.assertFalse(result["forecast_scope"])
                self.assertEqual(result["forecast_years"], 1)

    def test_invalid_report_or_period_is_rejected(self):
        with self.assertRaises(ValueError):
            resolve_report_workflow("Unknown report")
        with self.assertRaises(ValueError):
            resolve_report_workflow("Forecast Period Specific", "Unknown period")


if __name__ == "__main__":
    unittest.main()
