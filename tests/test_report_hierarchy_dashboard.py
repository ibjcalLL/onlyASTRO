"""UI contract tests for report hierarchy and dashboard navigation."""
from pathlib import Path


def source():
    return (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")


def test_language_selector_follows_reading_type_and_precedes_generate():
    text = source()
    reading = text.index("self.report_type_panel=BoxLayout")
    language = text.index('text="[b][color=F5D88B]REPORT LANGUAGE')
    generate = text.index("self.generate_btn=Button")
    assert reading < language < generate


def test_comparative_integrated_predictions_is_directly_selectable():
    text = source()
    assert '"Comparative Integrated Predictions"' in text
    assert 'elif reading_type == "Comparative Integrated Predictions":' in text
    assert 'section = build_special_comparative_report(' in text
    assert "astrology_required = (" in text
    assert '"Comparative Integrated Predictions"' in text
    assert '"Traditional Remedies & Guidance"' in text


def test_brand_intro_is_shared_without_creating_extra_top_level_dashboards():
    text = source()
    assert "def _add_brand_intro(self, parent):" in text
    assert "self._add_brand_intro(outer)" in text
    assert "self._add_brand_intro(report_box)" in text
    assert "self._add_brand_intro(history_box)" in text
    assert "intro=self._make_card(home_box" in text
    assert '_build_info_dashboard("insights","INTEGRATED INSIGHTS"' not in text


def test_reading_type_selector_uses_scrollable_modal_for_all_choices():
    text = source()
    assert "class ReportModeSelector(Button):" in text
    assert "def open_options(self, *_):" in text
    assert "popup_height = min(" in text
    assert "options.add_widget(item)" in text


def test_report_scope_selector_uses_android_safe_visible_popup():
    text = source()
    assert "class ReportModeSelector(Button):" in text
    assert "def open_options(self, *_):" in text
    assert 'title="Choose your report (" + str(len(self.values)) + " options)"' in text
    assert "ScrollView(do_scroll_x=False" in text
    assert "self.report_mode=ReportModeSelector(values=" in text


def test_report_scope_selection_updates_the_bound_filter_value():
    text = source()
    assert "self.text = self._display_text(value)" in text
    assert "self.report_mode.on_value_selected = self._update_report_mode" in text
    assert 'detailed = value == "Details Report"' in text
    assert "self.report_type_panel.disabled = not detailed" in text
    assert "self.forecast_panel.disabled = not forecast" in text
    for option in (
        "Overall Prediction",
        "Details Report",
        "Yearly Predictions - current year",
        "Monthly Prediction - current year",
        "Advanced Forecast - Next 5 year Prediction",
        "Traditional Remedies & Guidance",
    ):
        assert option in text


def test_explicit_birthplace_search_replaces_device_location_suggestion():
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
