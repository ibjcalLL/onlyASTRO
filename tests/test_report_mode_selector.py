"""Regression checks for the six-choice report selector."""
import ast
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "main.py").read_text(encoding="utf-8")


class ReportModeSelectorTests(unittest.TestCase):
    def test_six_report_choices_are_registered(self):
        expected = (
            "Overall Prediction",
            "Details Report",
            "Yearly Predictions - current year",
            "Monthly Prediction - current year",
            "Advanced Forecast - Next 5 year Prediction",
            "Traditional Remedies & Guidance",
        )
        match = re.search(r"self\.report_mode\s*=\s*ReportModeSelector\(values=\((.*?)\),height=", SOURCE, re.S)
        self.assertIsNotNone(match, "Report selector declaration is missing")
        values = tuple(re.findall(r'"([^"]+)"', match.group(1)))
        self.assertEqual(values, expected)

    def test_android_popup_sizes_scroll_content_for_all_six_choices(self):
        tree = ast.parse(SOURCE)
        selector = next(
            node for node in tree.body
            if isinstance(node, ast.ClassDef) and node.name == "ReportModeSelector"
        )
        open_options = next(
            node for node in selector.body
            if isinstance(node, ast.FunctionDef) and node.name == "open_options"
        )
        popup_source = ast.get_source_segment(SOURCE, open_options)
        self.assertIn("size_hint=(1, None)", popup_source)
        self.assertIn("options.height = dp(20) + len(self.values) * dp(54)", popup_source)
        self.assertIn("scroll.add_widget(options)", popup_source)
        self.assertIn("do_scroll_y=True", popup_source)
        self.assertIn("len(self.values)", popup_source)
        self.assertIn("popup.open()", popup_source)

    def test_dropdown_selection_updates_value_and_notifies_dashboard(self):
        tree = ast.parse(SOURCE)
        selector = next(
            node for node in tree.body
            if isinstance(node, ast.ClassDef) and node.name == "ReportModeSelector"
        )
        methods = {node.name: node for node in selector.body if isinstance(node, ast.FunctionDef)}
        self.assertIn("open_options", methods)
        self.assertIn("_select_option", methods)
        self.assertIn("_on_options_dismiss", methods)
        select_source = ast.get_source_segment(SOURCE, methods["_select_option"])
        self.assertIn("self.set_value(value)", select_source)
        self.assertIn("callback(self, value)", select_source)
        self.assertIn("popup.dismiss()", select_source)

    def test_generate_uses_selected_report_value_not_button_decoration(self):
        tree = ast.parse(SOURCE)
        generate = next(
            node for cls in tree.body if isinstance(cls, ast.ClassDef)
            for node in cls.body
            if isinstance(node, ast.FunctionDef) and node.name == "generate"
        )
        generate_source = ast.get_source_segment(SOURCE, generate)
        self.assertIn("selected_scope = self.report_mode.selected_value", generate_source)
        self.assertNotIn("selected_scope = self.report_mode.text", generate_source)

    def test_returning_from_remedy_mode_restores_a_valid_details_choice(self):
        tree = ast.parse(SOURCE)
        app = next(
            node for node in tree.body
            if isinstance(node, ast.ClassDef) and node.name == "JyotiSangamApp"
        )
        method = next(
            node for node in app.body
            if isinstance(node, ast.FunctionDef) and node.name == "_update_report_mode"
        )
        source = ast.get_source_segment(SOURCE, method)
        self.assertIn("self.reading_type.selected_value not in self.reading_type.values", source)
        self.assertIn('self.reading_type.set_value("Integrated reading")', source)

    def test_status_does_not_claim_birthplace_lookup_for_non_astrology_reports(self):
        self.assertIn('"Calculating report…"', SOURCE)
        self.assertIn("Resolving birthplace and historical timezone", SOURCE)
        self.assertNotIn("time-zone conversion may be approximate", SOURCE)

    def test_remedies_internal_reading_value_remains_supported(self):
        self.assertIn('self.reading_type.set_value("Traditional Remedies & Guidance")', SOURCE)


if __name__ == "__main__":
    unittest.main()
