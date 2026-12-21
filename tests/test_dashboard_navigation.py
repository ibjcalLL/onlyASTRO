"""Regression checks for the approved dashboard and independent Kundali workflow."""
from pathlib import Path


def source():
    return (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")


def test_navigation_contains_only_the_six_approved_dashboards():
    text = source()
    expected = 'nav_items=(("home","Home"),("report","Reports"),("kundali","Kundali"),("remedy","Remedy: Yantra and Mantra"),("matching","Horoscope Matching"),("settings","Settings"))'
    assert expected in text
    assert '("insights","Insights")' not in text
    assert '("history","History")' not in text


def test_kundali_opens_report_dashboard_without_auto_generating():
    text = source()
    assert 'def _open_kundali_report_setup(self, *_):' in text
    method = text.split("def _open_kundali_report_setup", 1)[1].split("def build(self):", 1)[0]
    assert 'self._kundali_mode_requested = False' in method
    assert "self.report_mode.set_value" not in method
    assert 'text="GENERATE KUNDALI"' in text
    assert "def _generate_kundali(self, *_):" in text


def test_all_nine_report_choices_and_four_forecast_periods_are_wired():
    text = source()
    workflow = (Path(__file__).resolve().parents[1] / "core" / "report_workflow.py").read_text(encoding="utf-8")
    for option in (
        "Overall Prediction", "Details Prediction", "Forecast Period Specific", "Astrology",
        "Numerology", "Palmistry", "Integrated Forecast Reading",
        "Comparative Integrated Prediction", "Traditional Remedies & Guidance",
    ):
        assert option in text
    for option in (
        "Yearly Prediction - Current Year", "Monthly Prediction - Current Year",
        "Advanced Forecast - Next 5 Years - Yearly Only",
        "Advanced Forecast - Next 5 Years (60 Months) - Monthly",
    ):
        assert option in workflow
    assert "from core.forecast_engine import build_future_forecast" in text
    assert "future = build_future_forecast(" in text
    assert "build_cross_system_remedies" in text


def test_report_and_kundali_generation_remain_distinct_branches():
    text = source()
    generate = text.split("    def generate(self,*_):", 1)[1].split("    def _calculate(", 1)[0]
    calculate = text.split("    def _calculate(", 1)[1].split("    def _error(", 1)[0]
    assert 'from core.report_workflow import resolve_generation_workflow' in generate
    assert 'action="kundali" if is_kundali_action else "report"' in generate
    assert 'data["kundali_mode"] = workflow["action"] == "kundali"' in generate
    assert 'elif data.get("kundali_mode"):' in calculate
    assert "section = build_kundali_report(" in calculate
    assert 'if data.get("forecast_scope"):' in calculate
    assert "section = build_future_forecast(" in calculate


def test_pending_kundali_mode_is_cleared_by_navigation_or_manual_selector_changes():
    text = source()
    assert "self._kundali_mode_requested = False" in text.split("def _update_report_mode", 1)[1].split("def _update_reading_type", 1)[0]
    assert 'if name != "report":' in text.split("def _switch_screen", 1)[1].split("def _add_brand_intro", 1)[0]


def test_birthplace_lookup_does_not_use_device_location():
    text = source()
    assert "Search worldwide places" in text
    assert "resolve_birthplace" in text
    assert "The app does not request GPS or use device location." in text
    assert "gps.configure(" not in text
    assert "Permission.ACCESS_FINE_LOCATION" not in text


def test_report_history_is_secondary_navigation_inside_reports():
    text = source()
    assert 'history_button=Button(text="Report history"' in text
    assert "history_button.bind(on_press=self.show_history)" in text
