"""Kundali dashboard supports selecting either report section group."""
from pathlib import Path


def test_kundali_dashboard_has_independent_chart_and_life_report_selection():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    dashboard = source.split("def _build_kundali_dashboard", 1)[1].split(
        "def _refresh_kundali_selection_status", 1
    )[0]
    assert 'text="Chart sections (8)"' in dashboard
    assert 'text="Life reports (8)"' in dashboard
    assert "self._set_kundali_section_group(technical_keys)" in dashboard
    assert "self._set_kundali_section_group(area_keys)" in dashboard


def test_kundali_group_selection_clears_non_selected_group_and_refreshes_count():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    method = source.split("def _set_kundali_section_group", 1)[1].split(
        "def _selected_kundali_sections", 1
    )[0]
    assert "check.active = key in selected" in method
    assert "self._refresh_kundali_selection_status()" in method
