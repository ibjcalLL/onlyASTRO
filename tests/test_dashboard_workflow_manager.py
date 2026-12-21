"""Dashboard-level generation orchestration contract."""
from pathlib import Path
import ast

from core.report_workflow import resolve_generation_workflow, REPORT_TYPES, FORECAST_PERIODS


def test_report_and_kundali_have_separate_visible_actions():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert 'text="GENERATE REPORT"' in source
    assert 'text="GENERATE KUNDALI"' in source
    assert "self.generate_btn.bind(on_press=self.generate)" in source
    assert "self.generate_kundali_btn.bind(on_press=self._generate_kundali)" in source
    assert "report_type=None if is_kundali_action else selected_scope" in source
    assert "forecast_period=None if is_kundali_action else self.forecast_period.selected_value" in source


def test_kundali_action_does_not_read_report_or_forecast_selection():
    result = resolve_generation_workflow(
        "kundali",
        report_type="not a report choice",
        forecast_period="not a forecast choice",
        kundali_sections=("rashi_d1", "vimshottari_dasha"),
        current_year=2026,
    )
    assert result["action"] == "kundali"
    assert result["forecast_scope"] is False
    assert result["forecast_period"] is None
    assert result["kundali_sections"] == ("rashi_d1", "vimshottari_dasha")


def test_report_action_never_inherits_kundali_section_selection():
    result = resolve_generation_workflow(
        "report", report_type="Overall Prediction",
        kundali_sections=("rashi_d1",), current_year=2026,
    )
    assert result["action"] == "report"
    assert result["kundali_sections"] == ()


def test_kundali_selection_matches_the_sixteen_dashboard_section_keys():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    expected = {
        "rashi_d1", "navamsa_d9", "planetary_positions", "lagna",
        "nakshatra_pada", "vimshottari_dasha", "yogas", "bhava_analysis",
        "life_personality", "life_forecast", "marriage_relationship", "career_job",
        "finance", "health_wellness", "dasha_periods", "dosha_remedies",
    }
    workflow = (Path(__file__).resolve().parents[1] / "core" / "report_workflow.py").read_text(encoding="utf-8")
    for key in expected:
        assert f'"{key}"' in source
        assert f'"{key}"' in workflow


def test_catalogues_have_no_duplicate_choices():
    assert len(REPORT_TYPES) == 9 == len(set(REPORT_TYPES))
    assert len(FORECAST_PERIODS) == 4 == len(set(FORECAST_PERIODS))


def test_generation_controls_share_busy_state():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "self.generate_btn.disabled = True" in source
    assert "self.generate_kundali_btn.disabled = True" in source
    assert "self.generate_btn.disabled=False; self.generate_kundali_btn.disabled=False" in source
