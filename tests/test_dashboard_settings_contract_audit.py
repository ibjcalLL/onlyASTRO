"""Cross-check current top-level dashboard and settings contracts."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_dashboard_has_distinct_remedy_and_matching_destinations():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    for label in ("Home", "Reports", "Kundali", "Horoscope Matching", "Settings"):
        assert label in source
    assert "All Yantras list" in source
    assert "All Mantras list" in source


def test_settings_language_and_reset_contracts_exist():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    assert "Choose English, বাংলা or हिन्दी reports" in source
    assert "clear_session_history" in source or "clear_history" in source
