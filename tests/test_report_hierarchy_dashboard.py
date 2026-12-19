"""UI contract tests for report hierarchy and dashboard navigation."""
from pathlib import Path


def source():
    return (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")


def test_language_selector_follows_reading_type_and_precedes_generate():
    text = source()
    reading = text.index("self.report_type_panel=BoxLayout")
    language = text.index('text="[b][color=F5D88B]REPORT LANGUAGE')
    generate = text.index('self.generate_btn=Button')
    assert reading < language < generate


def test_comparative_integrated_predictions_is_directly_selectable():
    text = source()
    assert '"Comparative Integrated Predictions"' in text
    assert 'elif reading_type == "Comparative Integrated Predictions":' in text
    assert 'section = special_comparison' in text
    assert 'reading_type in ("Integrated reading", "Astrology", "Comparative Integrated Predictions")' in text


def test_shared_brand_message_is_present_on_all_dashboard_pages():
    text = source()
    assert 'def _add_brand_intro(self, parent):' in text
    assert 'self._add_brand_intro(outer)' in text
    assert 'self._add_brand_intro(report_box)' in text
    assert 'self._add_brand_intro(history_box)' in text
    assert 'intro=self._make_card(home_box' in text


def test_reading_type_dropdown_has_room_for_all_choices():
    text = source()
    assert 'dropdown_height=dp(220)' in text



def test_report_scope_selector_uses_android_safe_visible_popup():
    text = source()
    assert "class ReportModeSelector(Button):" in text
    assert "def open_options(self, *_):" in text
    assert 'Popup(title="Choose your report"' in text
    assert "ScrollView(do_scroll_x=False" in text
    assert "self.report_mode=ReportModeSelector(values=" in text


def test_report_scope_selection_updates_the_bound_filter_value():
    text = source()
    assert "self.text = value" in text
    assert "self.report_mode.bind(text=self._update_report_mode)" in text
    assert 'detailed = value == "Details Report"' in text
    assert "self.report_type_panel.disabled = not detailed" in text
    assert "self.forecast_panel.disabled = not forecast" in text
    for option in (
        "Overall Prediction",
        "Details Report",
        "Yearly Predictions - current year",
        "Monthly Prediction - current year",
        "Advanced Forecast - Next 5 year Prediction",
    ):
        assert option in text


def test_current_mobile_location_button_and_callbacks_are_wired():
    text = source()
    assert 'Use my current mobile location (GPS / Network)' in text
    assert 'self.current_location_btn.bind(on_press=self.use_current_location)' in text
    assert 'Permission.ACCESS_FINE_LOCATION' in text
    assert 'Permission.ACCESS_COARSE_LOCATION' in text
    assert 'gps.configure(' in text
    assert 'gps.start(minTime=1000, minDistance=0)' in text
    assert 'self.fields["place"].text = place' in text
    assert 'reverse_geocode(lat, lon)' in text
