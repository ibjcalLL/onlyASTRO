"""Settings and Reports share one persisted report-language preference."""
from pathlib import Path


def test_language_preference_syncs_both_selectors_after_saving():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    method = source.split("def _save_report_language", 1)[1].split(
        "def _set_report_history_enabled", 1
    )[0]
    assert 'for selector_name in ("settings_language_spinner", "lang"):' in method
    assert "selector.text = language" in method
    assert 'self.config.set("preferences", "report_language", language)' in method
