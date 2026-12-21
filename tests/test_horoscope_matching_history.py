"""Horoscope Matching can save results through the existing privacy-controlled history."""
from pathlib import Path


def test_matching_result_save_is_disabled_until_calculation_completes():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    matching = source.split("def _build_matching_dashboard", 1)[1].split(
        "def _matching_place_text_changed", 1
    )[0]
    assert 'text="Save Matching Result to Local Report History"' in matching
    assert "disabled=True" in matching
    ready = source.split("def _matching_ready", 1)[1].split(
        "def _build_remedy_dashboard", 1
    )[0]
    assert "self.matching_save_button.disabled = not bool(str(summary).strip())" in ready


def test_matching_result_save_respects_privacy_and_restores_state_on_failure():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    method = source.split("def _save_matching_result", 1)[1].split(
        "def _build_remedy_dashboard", 1
    )[0]
    assert 'if not getattr(self, "_save_report_history", False):' in method
    assert 'from core.report_history_store import save_history' in method
    assert 'del self.report_history[20:]' in method
    assert "self.report_history = previous" in method
    assert '"name": "Horoscope Matching"' in method
