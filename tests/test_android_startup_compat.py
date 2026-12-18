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
    for choice in ("Male", "Female", "3rd Gender", "Transgender", "Kundali Reading", "Yearly Forecast", "Monthly Forecast", "All 5-Year Forecast Prediction"):
        assert choice in source
    assert "Add palm photographs (optional)" in source
    assert "self.palm_photo_enabled" in source
    assert "সব একসাথে" in source and "सब एक साथ" in source


def test_forecast_engine_supports_yearly_and_monthly_output_modes():
    source = (Path(__file__).resolve().parents[1] / "core" / "forecast_engine.py").read_text(encoding="utf-8")
    assert 'forecast_kind="both"' in source
    assert 'forecast_kind in ("both", "yearly")' in source
    assert 'forecast_kind in ("both", "monthly")' in source
