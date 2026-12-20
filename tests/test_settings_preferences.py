"""Regression tests for persistent Settings dashboard controls."""
from pathlib import Path


def source():
    return (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")


def test_report_language_preference_is_loaded_and_persisted():
    text = source()
    assert 'self.config.setdefaults("preferences", {"report_language": "English"})' in text
    assert 'self.config.get("preferences", "report_language")' in text
    assert 'self.config.set("preferences", "report_language", language)' in text
    assert 'self.config.write()' in text
    assert 'self.lang=Spinner(text=self._saved_report_language' in text


def test_settings_language_selector_synchronizes_with_report_language():
    text = source()
    assert 'self.settings_language_spinner.bind(text=self._save_report_language)' in text
    assert 'self.lang.bind(text=self._save_report_language)' in text


def test_session_history_clear_requires_confirmation_and_only_clears_memory():
    text = source()
    assert 'def _clear_session_history_prompt(self, *_):' in text
    assert 'Clear all reports stored in this session?' in text
    assert 'def _clear_session_history(self):' in text
    assert 'self.report_history = []' in text
    assert 'self.history_output.text = "No reports are stored in this session."' in text


def test_settings_controls_are_inside_existing_settings_dashboard():
    text = source()
    settings = text.split('if name == "settings":', 1)[1].split('if name == "palm_observations":', 1)[0]
    assert 'DEFAULT REPORT LANGUAGE' in settings
    assert 'Clear session report history' in settings
    assert 'self._clear_session_history_prompt' in settings
