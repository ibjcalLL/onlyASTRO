"""Regression tests for persistent Settings dashboard controls."""
from pathlib import Path


def source():
    return (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")


def test_report_language_preference_is_loaded_and_persisted():
    text = source()
    assert 'self.config.setdefaults("preferences", {"report_language": "English", "save_report_history": "true"})' in text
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
    assert 'Clear all saved reports stored on this device?' in text
    assert 'def _clear_session_history(self):' in text
    assert 'self.report_history = []' in text
    assert 'self.history_output.text = "No saved reports are stored on this device."' in text


def test_settings_controls_are_inside_existing_settings_dashboard():
    text = source()
    settings = text.split('if name == "settings":', 1)[1].split('if name == "palm_observations":', 1)[0]
    assert 'DEFAULT REPORT LANGUAGE' in settings
    assert 'Clear local report history' in settings
    assert 'self._clear_session_history_prompt' in settings


def test_local_report_history_preference_is_loaded_and_persisted():
    text = source()
    assert '"save_report_history": "true"' in text
    assert 'self._save_report_history = str(self.config.get("preferences", "save_report_history"))' in text
    assert 'self.save_history_checkbox.bind(active=self._set_report_history_enabled)' in text
    assert "apply_history_preference(" in text
    helper = (Path(__file__).resolve().parents[1] / "core/report_history_preferences.py").read_text(encoding="utf-8")
    assert 'config.set("preferences", "save_report_history", "true" if enabled else "false")' in helper
    assert 'if self._save_report_history:' in text
    assert 'clear_history(self._report_history_path)' in text


def test_privacy_disclosure_describes_persistent_local_history():
    text = source()
    assert "stored on this device in app-private storage" in text
    assert "up to 20 records" in text
    assert "Disable local history to clear the saved records" in text
