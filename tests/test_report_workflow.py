import unittest

from core.report_workflow import FORECAST_PERIODS, REPORT_TYPES, resolve_report_workflow


class ReportWorkflowTests(unittest.TestCase):
    def test_exact_nine_report_choices(self):
        self.assertEqual(len(REPORT_TYPES), 9)
        self.assertEqual(REPORT_TYPES[0], "Overall Prediction")
        self.assertEqual(REPORT_TYPES[-1], "Traditional Remedies & Guidance")

    def test_forecast_periods_map_to_requested_durations(self):
        expected = ((1, "yearly"), (1, "monthly"), (5, "yearly"), (5, "monthly"))
        for choice, (years, kind) in zip(FORECAST_PERIODS, expected):
            with self.subTest(choice=choice):
                result = resolve_report_workflow("Forecast Period Specific", choice, current_year=2026)
                self.assertTrue(result["forecast_scope"])
                self.assertEqual(result["forecast_year"], 2026)
                self.assertEqual(result["forecast_years"], years)
                self.assertEqual(result["forecast_period"], kind)

    def test_60_month_option_is_five_year_monthly_forecast(self):
        result = resolve_report_workflow(
            "Forecast Period Specific",
            "Advanced Forecast - Next 5 Years (60 Months) - Monthly",
            current_year=2026,
        )
        self.assertEqual((result["forecast_years"], result["forecast_period"]), (5, "monthly"))

    def test_individual_report_choices_map_to_the_correct_reading(self):
        expected = {
            "Astrology": "Astrology",
            "Numerology": "Numerology",
            "Palmistry": "Palmistry",
            "Integrated Forecast Reading": "Integrated reading",
            "Comparative Integrated Prediction": "Comparative Integrated Predictions",
            "Traditional Remedies & Guidance": "Traditional Remedies & Guidance",
        }
        for choice, reading in expected.items():
            with self.subTest(choice=choice):
                result = resolve_report_workflow(choice, current_year=2026)
                self.assertEqual(result["reading_type"], reading)
                self.assertFalse(result["forecast_scope"])

    def test_overall_and_details_are_distinct_report_modes(self):
        overall = resolve_report_workflow("Overall Prediction", current_year=2026)
        details = resolve_report_workflow("Details Prediction", current_year=2026)
        self.assertEqual(overall["mode"], "Overall prediction")
        self.assertEqual(details["mode"], "Detailed report")

    def test_invalid_report_or_missing_forecast_choice_is_rejected(self):
        with self.assertRaises(ValueError):
            resolve_report_workflow("not a report", current_year=2026)
        with self.assertRaises(ValueError):
            resolve_report_workflow("Forecast Period Specific", None, current_year=2026)


if __name__ == "__main__":
    unittest.main()
