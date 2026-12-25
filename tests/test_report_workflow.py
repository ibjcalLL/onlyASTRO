"""Regression tests for the independent Report and Kundali workflows."""
import unittest

from core.report_workflow import (
    FORECAST_PERIODS,
    REPORT_TYPES,
    resolve_generation_workflow,
    resolve_report_workflow,
)


class ReportWorkflowTests(unittest.TestCase):
    def test_exact_nine_report_choices(self):
        self.assertEqual(len(REPORT_TYPES), 9)
        self.assertEqual(len(REPORT_TYPES), len(set(REPORT_TYPES)))
        self.assertEqual(REPORT_TYPES[0], "Overall Prediction")
        self.assertEqual(REPORT_TYPES[-1], "Traditional Remedies & Guidance")

    def test_exact_four_forecast_periods(self):
        self.assertEqual(len(FORECAST_PERIODS), 4)
        self.assertEqual(len(FORECAST_PERIODS), len(set(FORECAST_PERIODS)))

    def test_forecast_periods_map_to_requested_durations(self):
        expected = ((1, "yearly"), (1, "monthly"), (5, "yearly"), (5, "monthly"))
        for choice, (years, kind) in zip(FORECAST_PERIODS, expected):
            with self.subTest(choice=choice):
                result = resolve_report_workflow(
                    "Period Specific Forecast", choice, current_year=2026
                )
                self.assertTrue(result["forecast_scope"])
                self.assertEqual(result["forecast_year"], 2026)
                self.assertEqual(result["forecast_years"], years)
                self.assertEqual(result["forecast_period"], kind)

    def test_individual_report_choices_map_to_correct_reading(self):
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
                self.assertEqual(
                    resolve_report_workflow(choice, current_year=2026)["reading_type"],
                    reading,
                )

    def test_overall_and_details_are_distinct_modes(self):
        self.assertEqual(
            resolve_report_workflow("Overall Prediction", current_year=2026)["mode"],
            "Overall prediction",
        )
        self.assertEqual(
            resolve_report_workflow("Details Prediction", current_year=2026)["mode"],
            "Detailed report",
        )

    def test_invalid_report_and_missing_forecast_period_are_rejected(self):
        with self.assertRaises(ValueError):
            resolve_report_workflow("not a report", current_year=2026)
        with self.assertRaises(ValueError):
            resolve_report_workflow(
                "Period Specific Forecast", None, current_year=2026
            )


class GenerationWorkflowIsolationTests(unittest.TestCase):
    def test_kundali_ignores_report_and_forecast_values(self):
        selected = ("rashi_d1", "vimshottari_dasha")
        result = resolve_generation_workflow(
            "kundali",
            report_type="not a report choice",
            forecast_period="not a forecast choice",
            kundali_sections=selected,
            current_year=2026,
        )
        self.assertEqual(result["action"], "kundali")
        self.assertEqual(result["reading_type"], "Astrology")
        self.assertFalse(result["forecast_scope"])
        self.assertIsNone(result["forecast_period"])
        self.assertEqual(result["kundali_sections"], selected)

    def test_kundali_requires_at_least_one_supported_section(self):
        for sections in ((), ("not-real",)):
            with self.subTest(sections=sections):
                with self.assertRaises(ValueError):
                    resolve_generation_workflow("kundali", kundali_sections=sections)

    def test_kundali_deduplicates_and_filters_section_keys(self):
        result = resolve_generation_workflow(
            "kundali",
            kundali_sections=("rashi_d1", "rashi_d1", "unknown", "navamsa_d9"),
        )
        self.assertEqual(result["kundali_sections"], ("rashi_d1", "navamsa_d9"))

    def test_report_does_not_inherit_kundali_sections(self):
        result = resolve_generation_workflow(
            "report",
            report_type="Overall Prediction",
            kundali_sections=("rashi_d1",),
            current_year=2026,
        )
        self.assertEqual(result["action"], "report")
        self.assertEqual(result["kundali_sections"], ())

    def test_invalid_generation_action_is_rejected(self):
        with self.assertRaises(ValueError):
            resolve_generation_workflow("combined")


if __name__ == "__main__":
    unittest.main()
