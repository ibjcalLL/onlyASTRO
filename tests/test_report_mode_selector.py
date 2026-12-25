"""Regression checks for the approved nine-choice Report dashboard workflow."""
import ast
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "main.py").read_text(encoding="utf-8")
WORKFLOW = (ROOT / "core" / "report_workflow.py").read_text(encoding="utf-8")


class ReportModeSelectorTests(unittest.TestCase):
    def test_nine_report_choices_are_registered_in_approved_order(self):
        expected = (
            "Overall Prediction", "Details Prediction", "Forecast Period Specific",
            "Astrology", "Numerology", "Palmistry", "Integrated Forecast Reading",
            "Comparative Integrated Prediction", "Traditional Remedies & Guidance",
        )
        match = re.search(r'self\\.report_mode\\s*=\\s*ReportModeSelector\\(\\s*values=\\((.*?)\\),\\s*height=', SOURCE, re.S)
        self.assertIsNotNone(match, "Report selector declaration is missing")
        self.assertEqual(tuple(re.findall(r'"([^"]+)"', match.group(1))), expected)

    def test_four_forecast_periods_are_registered_in_approved_order(self):
        expected = (
            "Yearly Prediction - Current Year",
            "Monthly Prediction - Current Year",
            "Advanced Forecast - Next 5 Years - Yearly Only",
            "Advanced Forecast - Next 5 Years (60 Months) - Monthly",
        )
        tree = ast.parse(WORKFLOW)
        assignment = next(
            node for node in tree.body
            if isinstance(node, ast.Assign)
            and any(isinstance(target, ast.Name) and target.id == "FORECAST_PERIODS" for target in node.targets)
        )
        self.assertEqual(ast.literal_eval(assignment.value), expected)

    def test_forecast_panel_is_only_enabled_for_forecast_specific_selection(self):
        tree = ast.parse(SOURCE)
        app = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "JyotiSangamApp")
        method = next(node for node in app.body if isinstance(node, ast.FunctionDef) and node.name == "_update_report_mode")
        body = ast.get_source_segment(SOURCE, method)
        self.assertIn('forecast = value == "Forecast Period Specific"', body)
        self.assertIn("self.forecast_panel.disabled = not forecast", body)

    def test_report_generation_uses_the_canonical_workflow_contract(self):
        self.assertIn("from core.report_workflow import resolve_generation_workflow", SOURCE)
        self.assertIn("selected_scope = None if is_kundali_action else self.report_mode.selected_value", SOURCE)
        self.assertIn("forecast_period=None if is_kundali_action else self.forecast_period.selected_value", SOURCE)

    def test_kundali_remains_a_separate_generation_mode(self):
        self.assertIn('text="GENERATE KUNDALI"', SOURCE)
        self.assertIn('data["kundali_mode"] = workflow["action"] == "kundali"', SOURCE)
        calculation = SOURCE.split("    def _calculate(", 1)[1].split("    def _error(", 1)[0]
        self.assertIn('elif data.get("kundali_mode"):', calculation)
        self.assertIn("section = build_kundali_report(", calculation)

    def test_report_selector_uses_native_spinner_dropdown_on_android(self):
        tree = ast.parse(SOURCE)
        selector = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "ReportModeSelector")
        self.assertTrue(any(isinstance(base, ast.Name) and base.id == "Spinner" for base in selector.bases))
        methods = {node.name: node for node in selector.body if isinstance(node, ast.FunctionDef)}
        self.assertIn("__init__", methods)
        self.assertIn("_on_spinner_text", methods)
        init_body = ast.get_source_segment(SOURCE, methods["__init__"])
        self.assertIn("super().__init__(values=self.values, **kwargs)", init_body)
        self.assertIn("self.bind(text=self._on_spinner_text)", init_body)
        self.assertIn("option_cls", init_body)
        self.assertNotIn("dropdown_width", init_body)
        self.assertIn("sync_height", init_body)
        self.assertIn("def set_value(self, value, notify=False):", SOURCE)

    def test_remedy_reading_remains_supported_by_workflow_contract(self):
        self.assertIn('"Traditional Remedies & Guidance": "Traditional Remedies & Guidance"', WORKFLOW)


if __name__ == "__main__":
    unittest.main()
