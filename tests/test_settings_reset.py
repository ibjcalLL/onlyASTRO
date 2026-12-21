"""Regression tests for safe Settings reset behaviour."""
from pathlib import Path


def test_settings_reset_is_confirmed_and_restores_english():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "def _reset_preferences_prompt(self, *_):" in source
    assert "Restore the default report language to English?" in source
    assert 'self.config.set("preferences", "report_language", "English")' in source
    assert 'self._saved_report_language = "English"' in source
    assert 'selector.text = "English"' in source


def test_settings_reset_does_not_clear_reports_or_exported_files():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    reset = source.split("def _reset_preferences(self):", 1)[1].split("def _clear_session_history_prompt", 1)[0]
    assert "report_history" not in reset
    assert "os.remove" not in reset
    assert "shutil.rmtree" not in reset
    assert "Restore default report language" in source
    assert "reset_preferences.bind(on_press=self._reset_preferences_prompt)" in source


def test_reset_keeps_local_history_preference_and_saved_reports_untouched():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    reset = source.split("def _reset_preferences(self):", 1)[1].split("def _delete_exported_reports_prompt", 1)[0]
    assert "save_report_history" not in reset
    assert "clear_history" not in reset
