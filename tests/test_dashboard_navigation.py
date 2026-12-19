"""Regression checks for the consolidated JyotiSangam navigation."""
from pathlib import Path


def test_navigation_is_concise_and_domain_dashboards_are_merged():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    expected_tabs = (
        '("home","Home"),("insights","Insights"),("report","Reports"),'
        '("history","History"),("settings","Settings")'
    )
    assert expected_tabs in source
    assert '("astrology","Astrology")' not in source
    assert '("numerology","Numerology")' not in source
    assert '("palmistry","Palmistry")' not in source


def test_integrated_insights_keeps_all_three_domains_and_bilateral_palm_form():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert '_build_info_dashboard("insights","INTEGRATED INSIGHTS"' in source
    assert 'if name in ("palmistry", "insights"):' in source
    assert '("ASTROLOGY • INDIAN & INTERNATIONAL"' in source
    assert '("NUMEROLOGY • MULTI-METHOD"' in source
    assert '("PALMISTRY • LEFT + RIGHT HAND"' in source
    assert '("COMBINED SANGAM ANALYSIS"' in source


def test_forecast_and_remedy_engine_remains_wired_into_report_generation():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "from core.forecast_engine import build_future_forecast" in source
    assert "future = build_future_forecast(" in source
    assert "build_cross_system_remedies" in source
    assert '("PREMIUM REPORT EXPERIENCE"' in source



def test_report_type_selector_is_bound_and_selection_is_consumed_by_generation():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert 'self.reading_type.bind(text=self._update_reading_type)' in source
    assert 'self._update_report_mode(self.report_mode, self.report_mode.text)' in source
    assert 'reading_type = ("Astrology" if selected_scope == "Kundali Reading" else self.reading_type.text) if detailed_scope else "Integrated reading"' in source
    assert 'elif reading_type == "Numerology":' in source
    assert 'else:\n                section = build_palmistry_report(palm_inputs, code)' in source


def test_settings_bengali_and_hindi_copy_uses_android_native_text_renderer():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert 'render_android_text_bitmap(' in source
    assert 'JYOTISANGAM_SETTINGS_NATIVE_TEXT_FALLBACK' in source
    assert 'apply_script_fonts(description)' in source


def test_report_scope_initialization_runs_after_forecast_panel_exists():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert source.index('form_card.add_widget(self.forecast_panel)') < source.index(
        'self._update_report_mode(self.report_mode, self.report_mode.text)'
    )


def test_android_palm_uri_reader_does_not_depend_on_jnius_jarray_export():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "from jnius import autoclass, jarray" not in source
    assert "value = int(stream.read())" in source
    assert "20 * 1024 * 1024" in source


def test_settings_and_footer_fallback_never_expose_font_markup_tags():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert 'body = Label(text=description, markup=False,' in source
    assert 'self.footer_message = Label(text=self.footer_messages[0],' in source
    assert 'self.footer_message.text = message' in source
