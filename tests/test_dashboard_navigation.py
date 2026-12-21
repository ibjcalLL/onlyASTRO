"""Regression checks for the approved five-dashboard navigation."""
from pathlib import Path


def source():
    return (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")


def test_navigation_contains_only_the_five_approved_dashboards():
    text = source()
    expected = 'nav_items=(("home","Home"),("report","Reports"),("kundali","Kundali"),("remedy","Remedy: Yantra and Mantra"),("matching","Horoscope Matching"),("settings","Settings"))'
    assert expected in text
    assert '("insights","Insights")' not in text
    assert '("history","History")' not in text
    assert '("astrology","Astrology")' not in text
    assert '("numerology","Numerology")' not in text
    assert '("palmistry","Palmistry")' not in text


def test_palm_observations_are_an_inner_reports_flow_not_a_top_level_dashboard():
    text = source()
    assert '_build_info_dashboard("palm_observations","PALM OBSERVATIONS"' in text
    assert 'if name == "palm_observations":' in text
    assert 'palm_button.bind(on_press=lambda *_: self._switch_screen("palm_observations"))' in text
    assert 'button.bind(on_press=lambda *_: self._switch_screen("report"))' in text
    assert '_build_info_dashboard("insights","INTEGRATED INSIGHTS"' not in text


def test_kundali_prepares_report_dashboard_without_auto_generating_or_mixing_outputs():
    text = source()
    assert 'generate = Button(text="Open Reports to Generate Kundali"' in text
    assert 'generate.bind(on_press=self._open_kundali_report_setup)' in text
    assert 'def _open_kundali_report_setup(self, *_):' in text
    assert 'self._kundali_mode_requested = True' in text
    assert 'self.generate()' not in text[text.index("def _open_kundali_report_setup"):text.index("def build(self):")]


def test_birth_details_completion_updates_when_fields_change():
    text = source()
    assert 'field.on_value_selected = lambda *_: self._update_birth_details_status()' in text
    assert 'field.bind(text=lambda *_: self._update_birth_details_status())' in text
    assert 'self.birth_details_status.text = "Birth details complete' in text


def test_six_report_choices_and_forecast_remedy_engines_remain_wired():
    text = source()
    for option in (
        "Overall Prediction",
        "Details Report",
        "Yearly Predictions - current year",
        "Monthly Prediction - current year",
        "Advanced Forecast - Next 5 year Prediction",
        "Traditional Remedies & Guidance",
    ):
        assert option in text
    assert "from core.forecast_engine import build_future_forecast" in text
    assert "future = build_future_forecast(" in text
    assert "build_cross_system_remedies" in text



def test_report_selector_popup_has_large_six_option_viewport():
    text = source()
    assert 'title="Choose your report (" + str(len(self.values)) + " options)"' in text
    assert 'max(dp(300), Window.height * .78)' in text
    assert 'Window.height * .92' in text
    assert 'size_hint=(.96, None), height=popup_height' in text
    assert 'height=dp(52)' in text
    assert 'scroll.add_widget(options)' in text

def test_report_type_selector_is_bound_and_consumed_by_generation():
    text = source()
    assert "self.reading_type.on_value_selected = self._update_reading_type" in text
    assert "self._update_report_mode(self.report_mode, self.report_mode.selected_value)" in text
    assert 'reading_type = ("Traditional Remedies & Guidance" if remedy_only_scope else' in text
    assert 'elif reading_type == "Numerology":' in text
    assert "section = build_palmistry_report(palm_inputs, code, {\"left\": data.get(\"left_palm_photo\"), \"right\": data.get(\"right_palm_photo\")})" in text



def test_pending_kundali_mode_is_cleared_by_navigation_or_manual_selector_changes():
    text = source()
    switch = text.split("def _switch_screen", 1)[1].split("def _add_brand_intro", 1)[0]
    report_mode = text.split("def _update_report_mode", 1)[1].split("def _update_reading_type", 1)[0]
    reading_type = text.split("def _update_reading_type", 1)[1].split("def _toggle_palm_photos", 1)[0]
    assert 'if name != "report":' in switch
    assert "self._kundali_mode_requested = False" in switch
    assert "self._kundali_mode_requested = False" in report_mode
    assert "self._kundali_mode_requested = False" in reading_type


def test_kundali_mode_survives_validation_and_is_consumed_only_before_calculation():
    text = source()
    generate = text.split("    def generate(self,*_):", 1)[1].split("    def _calculate(", 1)[0]
    assert generate.index("if required:") < generate.index("self._kundali_mode_requested = False")
    assert generate.index("self._kundali_mode_requested = False") < generate.index("threading.Thread(")


def test_settings_and_footer_keep_indic_rendering_fallbacks():
    text = source()
    assert "render_android_text_bitmap(" in text
    assert "JYOTISANGAM_SETTINGS_NATIVE_TEXT_FALLBACK" in text
    assert 'body = Label(text=description, markup=False,' in text
    assert 'self.footer_message = Label(text=self.footer_messages[0],' in text


def test_home_dashboard_exposes_all_approved_workspace_shortcuts():
    text = source()
    home = text.split('home=Screen(name="home")', 1)[1].split(
        'report_screen=Screen(name="report")', 1
    )[0]
    assert "EXPLORE YOUR JYOTISANGAM WORKSPACE" in home
    for label, target in (
        ("Reports", "report"),
        ("Kundali", "kundali"),
        ("Horoscope Matching", "matching"),
        ("Yantra and Mantra", "remedy"),
        ("Settings", "settings"),
    ):
        assert f'("{label}", "{target}"' in home
    assert "self._switch_screen(screen)" in home
    assert "without re-entering your shared birth details" in home


def test_settings_privacy_copy_matches_persistent_local_history_controls():
    text = source()
    assert "stored on this device in app-private storage" in text
    assert "PDF exports are stored separately" in text
    assert "Reports are held in memory for the current app session" not in text

def test_matching_intro_describes_the_assessments_actually_run():
    text = source()
    matching = text.split("def _build_matching_dashboard", 1)[1].split("def _matching_place_text_changed", 1)[0]
    for label in ("Ashtakoota", "Manglik", "Rajju", "Vedha", "Mahendra", "Stree Deergha", "D1/D9"):
        assert label in matching

def test_six_top_level_dashboards_are_registered():
    text = source()
    expected = 'nav_items=(("home","Home"),("report","Reports"),("kundali","Kundali"),("remedy","Remedy: Yantra and Mantra"),("matching","Horoscope Matching"),("settings","Settings"))'
    assert expected in text
