undefined

class GenerationWorkflowIsolationTests(unittest.TestCase):
    def test_kundali_action_ignores_report_and_forecast_selection(self):
        from core.report_workflow import resolve_generation_workflow
        result = resolve_generation_workflow(
            "kundali", report_type="Forecast Period Specific",
            forecast_period="not a valid forecast",
            kundali_sections=("rasi_chart", "dashas"), current_year=2026,
        )
        self.assertEqual(result["action"], "kundali")
        self.assertEqual(result["reading_type"], "Astrology")
        self.assertFalse(result["forecast_scope"])
        self.assertIsNone(result["forecast_period"])
        self.assertEqual(result["kundali_sections"], ("rasi_chart", "dashas"))

    def test_kundali_requires_at_least_one_known_section(self):
        from core.report_workflow import resolve_generation_workflow
        with self.assertRaises(ValueError):
            resolve_generation_workflow("kundali", kundali_sections=())
        with self.assertRaises(ValueError):
            resolve_generation_workflow("kundali", kundali_sections=("unknown",))

    def test_report_action_does_not_receive_kundali_sections(self):
        from core.report_workflow import resolve_generation_workflow
        result = resolve_generation_workflow(
            "report", report_type="Overall Prediction",
            kundali_sections=("rasi_chart",), current_year=2026,
        )
        self.assertEqual(result["action"], "report")
        self.assertEqual(result["kundali_sections"], ())

    def test_invalid_action_is_rejected(self):
        from core.report_workflow import resolve_generation_workflow
        with self.assertRaises(ValueError):
            resolve_generation_workflow("combined")
