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
        match = re.search(r'self\.report_mode\s*=\s*ReportModeSelector\(\s*values=\((.*?)\),\s*height=', SOURCE, re.S)
        self.assertIsNotNone(match, "Report selector declaration is missing")
        self.assertEqual(tuple(re.findall(r'"([^"]+)"', match.group(1))), expected)

    def test_four_forecast_periods_are_registered_in_approved_order(self):
        expected = (
            "Yearly Prediction - Current Year",
            "Monthly Prediction - Current Year",
            "Advanced Forecast - Next 5 Years - Yearly Only",
            "Advanced Forecast - Next 5 Years (60 Months) - Monthly",
        )
        match = re.search(r'FORECAST_PERIODS\s*=\s*\((.*?)\)', WORKFLOW, re.S)
        self.assertIsNotNone(match)
        self.assertEqual(tuple(re.findall(r'"([^"]+)"', match.group(1))), expected)

    def test_forecast_panel_is_only_enabled_for_forecast_specific_selection(self):
        tree = ast.parse(SOURCE)
        app = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "JyotiSangamApp")
        method = next(node for node in app.body if isinstance(node, ast.FunctionDef) and node.name == "_update_report_mode")
        body = ast.get_source_segment(SOURCE, method)
        self.assertIn('forecast = value == "Forecast Period Specific"', body)
        self.assertIn("self.forecast_panel.disabled = not forecast", body)

    def test_report_generation_uses_the_canonical_workflow_contract(self):
        self.assertIn("from core.report_workflow import resolve_report_workflow", SOURCE)
        self.assertIn("selected_scope = self.report_mode.selected_value", SOURCE)
        self.assertIn("self.forecast_period.selected_value", SOURCE)

    def test_kundali_remains_a_separate_generation_mode(self):
        self.assertIn('self.generate_btn.text = "GENERATE KUNDALI"', SOURCE)
        self.assertIn('data["kundali_mode"] = bool(getattr(self, "_kundali_mode_requested", False))', SOURCE)
        self.assertIn('elif data.get("kundali_mode"):', SOURCE)
        self.assertIn("section = build_kundali_report(", SOURCE)

    def test_dropdown_remains_scrollable_on_android(self):
        tree = ast.parse(SOURCE)
        selector = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "ReportModeSelector")
        method = next(node for node in selector.body if isinstance(node, ast.FunctionDef) and node.name == "open_options")
        body = ast.get_source_segment(SOURCE, method)
        self.assertIn("scroll.add_widget(options)", body)
        self.assertIn("do_scroll_y=True", body)

    def test_remedy_reading_remains_supported_by_workflow_contract(self):
        self.assertIn('"Traditional Remedies & Guidance": "Traditional Remedies & Guidance"', WORKFLOW)


if __name__ == "__main__":
    unittest.main()
