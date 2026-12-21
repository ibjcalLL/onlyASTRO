"""Regression tests for in-app privacy disclosures."""
from pathlib import Path


def test_privacy_details_disclose_session_and_lookup_data_flows():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "def _show_privacy_details(self, *_):" in source
    assert "Report history is stored on this device in app-private storage" in source
    assert "report-language preference is saved" in source
    assert "typed place query is sent over HTTPS" in source
    assert "OpenStreetMap Nominatim" in source
    assert "does not request GPS or use device location" in source


def test_privacy_details_distinguish_session_clear_from_exported_files():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "PDF exports are stored separately and are not removed when report history is cleared. Clearing history does not" in source
    assert "privacy_details.bind(on_press=self._show_privacy_details)" in source
    assert "View privacy and data handling details" in source
