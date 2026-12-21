"""Catch unsupported Kivy Spinner constructor properties before Android packaging."""
import ast
from pathlib import Path


def test_spinner_constructors_do_not_use_unsupported_dropdown_height():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    spinner_calls = [
        node for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "Spinner"
    ]
    assert spinner_calls, "Expected app to define at least one Spinner"
    for call in spinner_calls:
        unsupported = [kw.arg for kw in call.keywords if kw.arg == "dropdown_height"]
        assert not unsupported, "Kivy Spinner does not accept dropdown_height"


def test_report_reading_choices_remain_available_after_spinner_fix():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    for choice in (
        "Integrated reading", "Astrology", "Numerology", "Palmistry",
        "Comparative Integrated Predictions",
    ):
        assert choice in source


def test_gender_optional_palms_and_forecast_controls_exist():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    for choice in ("Male", "Female", "3rd Gender", "Transgender", "GENERATE KUNDALI"):
        assert choice in source
    workflow = (Path(__file__).resolve().parents[1] / "core" / "report_workflow.py").read_text(encoding="utf-8")
    for period in (
        "Yearly Prediction - Current Year", "Monthly Prediction - Current Year",
        "Advanced Forecast - Next 5 Years - Yearly Only",
        "Advanced Forecast - Next 5 Years (60 Months) - Monthly",
    ):
        assert period in workflow
    assert "Add palm photographs (optional)" in source
    assert "self.palm_photo_enabled" in source
    assert "সব একসাথে" in source and "सब एक साथ" in source


def test_forecast_engine_supports_yearly_and_monthly_output_modes():
    source = (Path(__file__).resolve().parents[1] / "core" / "forecast_engine.py").read_text(encoding="utf-8")
    assert 'forecast_kind="both"' in source
    assert 'forecast_kind in ("both", "yearly")' in source
    assert 'forecast_kind in ("both", "monthly")' in source


def test_optional_palm_window_is_visible_and_disabled_until_opt_in():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert 'palm_photo_card.height = dp(288)' in source
    assert 'self.palm_photo_card.disabled = not active' in source
    assert 'Optional • not attached' in source


def test_trilingual_footer_and_report_use_bundled_unicode_fonts():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "self.footer_messages = [" in source
    assert "render_android_text_bitmap(" in source
    assert "self.footer_messages[0], footer_path" in source
    assert 'Label(text=self.footer_messages[0]' in source
    assert 'font_name="JyotiLatin"' in source


def test_kundali_reading_uses_astrology_report_path():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "from core.kundali_report import build_kundali_report" in source
    assert "def _open_kundali_report_setup(self, *_):" in source
    assert 'text="GENERATE KUNDALI"' in source
    assert "def _generate_kundali(self, *_):" in source
    assert "self.generate_kundali_btn.disabled = True" in source


def test_monthly_forecast_does_not_display_annual_heading():
    source = (Path(__file__).resolve().parents[1] / "core" / "forecast_engine.py").read_text(encoding="utf-8")
    assert 'if forecast_kind in ("both", "yearly"):' in source
    assert 'if forecast_kind in ("both", "monthly"):' in source



def test_palm_photo_description_wraps_and_explains_optional_reference_only_use():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "OPTIONAL PALM PHOTOGRAPHS • BOTH HANDS" in source
    assert "Tick the option above to attach left and right palm photographs." in source
    assert "does not automatically label named palm lines" in source
    assert "palm_description.bind(width=" in source
    assert "Images receive quality and crease-texture diagnostics in the Palmistry report" in source


def test_android_photo_picker_falls_back_to_content_resolver_for_uri_paths():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert 'raw_source.startswith("file://")' in source
    assert "Some Android providers return a URI-like path" in source
    assert "resolver.openInputStream(uri)" in source
    assert "maximum 20 MB each" in source


def test_footer_has_room_for_multiline_trilingual_text():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert 'height=dp(58), color=(1,.88,.55,1)' in source
    assert "def _rotate_footer_message" in source



def test_birthplace_lookup_does_not_use_device_location():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "Search worldwide places" in source
    assert "resolve_birthplace" in source
    assert "The app does not request GPS or use device location." in source
    assert "gps.configure(" not in source
    assert "manager.requestLocationUpdates(" not in source


def test_no_device_location_listener_or_background_location_path_exists():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "LocationManager" not in source
    assert "requestLocationUpdates" not in source
    assert "removeUpdates" not in source
    assert "The app does not request GPS or use device location." in source
