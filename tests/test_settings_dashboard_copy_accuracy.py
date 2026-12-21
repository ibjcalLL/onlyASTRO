"""Settings and report history labels match actual local persistence behavior."""
from pathlib import Path


def test_settings_dashboard_discloses_persistent_local_history_and_separate_exports():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "Reports remain in memory for this session and are cleared when the app closes." not in source
    assert "When enabled, report text and display metadata are stored locally in app-private storage" in source
    assert "PDF exports are stored separately and can be deleted from Settings." in source


def test_history_screen_and_language_reset_controls_use_accurate_labels():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "LOCAL REPORT HISTORY" in source
    assert 'text="Restore default report language"' in source
    assert 'title="Restore default report language"' in source
    assert 'text="Restore English"' in source
