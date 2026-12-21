"""Matching profiles reuse the canonical Home birth-date and time selectors."""
from pathlib import Path


def test_matching_uses_date_and_time_selectors_instead_of_free_text():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    matching = source.split("def _build_matching_dashboard", 1)[1].split(
        "def _matching_place_text_changed", 1
    )[0]
    assert 'if key == "date":' in matching
    assert "field = BirthDateSelector()" in matching
    assert 'elif key == "time":' in matching
    assert "field = BirthTimeSelector()" in matching


def test_matching_passes_canonical_iso_date_and_24_hour_time_to_validation():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    calculation = source.split("def _calculate_matching", 1)[1].split(
        "def _matching_ready", 1
    )[0]
    assert 'fields["date"].value.strip()' in calculation
    assert 'fields["time"].value.strip()' in calculation
    assert 'fields["date"].text.strip()' not in calculation
    assert 'fields["time"].text.strip()' not in calculation
