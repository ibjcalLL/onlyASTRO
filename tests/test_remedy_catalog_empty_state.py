"""Remedy catalogue search gives feedback when no entries match."""
from pathlib import Path


def test_remedy_catalog_filter_displays_mantra_and_yantra_empty_states():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    method = source.split("def _open_remedy_catalog", 1)[1].split(
        "def _open_exhaustive_mantra_table", 1
    )[0]
    assert 'No Mantras match this search.' in method
    assert 'No Yantras match this search.' in method
    assert "if not visible_count:" in method
    assert "listing.add_widget(empty_state)" in method
