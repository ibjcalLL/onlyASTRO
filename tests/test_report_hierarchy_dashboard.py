"""UI contract tests for the approved report hierarchy and independent Kundali action."""
from pathlib import Path


def source():
    return (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")


def test_report_language_and_generate_actions_follow_report_selectors():
    text = source()
    report = text.index("self.report_mode=ReportModeSelector")
    language = text.index('text="[b][color=F5D88B]REPORT LANGUAGE')
    generate = text.index("self.generate_btn=Button")
    assert report < language < generate
    assert 'text="GENERATE REPORT"' in text
    assert 'text="GENERATE KUNDALI"' in text
    assert "self.generate_kundali_btn.bind(on_press=self._generate_kundali)" in text


def test_comparative_integrated_prediction_is_directly_selectable():
    text = source()
    assert '"Comparative Integrated Prediction"' in text
    assert 'elif reading_type == "Comparative Integrated Predictions":' in text
    assert 'section = build_special_comparative_report(' in text
    assert '"Traditional Remedies & Guidance"' in text


def test_brand_intro_is_shared_without_creating_extra_top_level_dashboards():
    text = source()
    assert "def _add_brand_intro(self, parent):" in text
    assert "self._add_brand_intro(outer)" in text
    assert "self._add_brand_intro(report_box)" in text
    assert "self._add_brand_intro(history_box)" in text
    assert 'intro=self._make_card(home_box' in text
    assert '_build_info_dashboard("insights","INTEGRATED INSIGHTS"' not in text


def test_report_selector_uses_native_spinner_and_exact_nine_choices():
    text = source()
    assert "class ReportModeSelector(Spinner):" in text
    assert "def _on_spinner_text(self, _spinner, value):" in text
    assert "def set_value(self, value, notify=False):" in text
    assert "option_cls" in text
    assert "dropdown_width" not in text
    assert "sync_height" in text
    assert 'values=("Overall Prediction","Details Prediction","Period Specific Forecast",' in text
    assert '"Comparative Integrated Prediction","Traditional Remedies & Guidance")' in text


def test_forecast_period_selector_is_conditional_and_contains_four_options():
    text = source()
    assert 'forecast = value == "Period Specific Forecast"' in text
    assert "self.forecast_panel.disabled = not forecast" in text
    for option in (
        "Yearly Prediction - Current Year", "Monthly Prediction - Current Year",
        "Advanced Forecast - Next 5 Years - Yearly Only",
        "Advanced Forecast - Next 5 Years (60 Months) - Monthly",
    ):
        assert option in text


def test_explicit_birthplace_search_does_not_use_device_location():
    text = source()
    assert "Choose Birthplace from List" in text
    assert "Search worldwide places" in text
    assert "resolve_birthplace" in text
    assert "The app does not request GPS or use device location." in text
    assert "gps.configure(" not in text
    assert "Permission.ACCESS_FINE_LOCATION" not in text


def test_report_history_is_secondary_navigation_inside_reports():
    text = source()
    assert 'history_button=Button(text="Report history"' in text
    assert "history_button.bind(on_press=self.show_history)" in text
    assert '("history","History")' not in text
