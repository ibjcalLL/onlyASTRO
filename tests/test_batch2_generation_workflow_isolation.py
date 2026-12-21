import unittest

from core.report_workflow import resolve_generation_workflow


class GenerationWorkflowIsolationTests(unittest.TestCase):
    def test_kundali_route_ignores_report_type_and_forecast_period(self):
        result = resolve_generation_workflow(
            "kundali", report_type="Forecast Period Specific",
            forecast_period="Advanced Forecast - Next 5 Years (60 Months) - Monthly",
            kundali_sections=["rashi_d1"], current_year=2099,
        )
        self.assertEqual(result["action"], "kundali")
        self.assertEqual(result["kundali_sections"], ("rashi_d1",))
        self.assertFalse(result["forecast_scope"])
        self.assertIsNone(result["forecast_year"])

    def test_report_route_does_not_retain_kundali_sections(self):
        result = resolve_generation_workflow(
            "report", report_type="Numerology",
            kundali_sections=["rashi_d1", "navamsa_d9"], current_year=2027,
        )
        self.assertEqual(result["action"], "report")
        self.assertEqual(result["reading_type"], "Numerology")
        self.assertEqual(result["kundali_sections"], ())

    def test_kundali_requires_at_least_one_supported_section(self):
        for sections in (None, [], ["unknown"], [None]):
            with self.subTest(sections=sections):
                with self.assertRaises(ValueError):
                    resolve_generation_workflow("kundali", kundali_sections=sections)

    def test_unknown_action_is_rejected(self):
        with self.assertRaises(ValueError):
            resolve_generation_workflow("other")


if __name__ == "__main__":
    unittest.main()
