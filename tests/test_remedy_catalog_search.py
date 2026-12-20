"""Search support for the Remedy Yantra and Mantra catalogues."""
from pathlib import Path

from core.remedy_catalog import MANTRAS, YANTRAS


def test_all_remedy_entries_have_searchable_core_fields():
    for entry in (*YANTRAS, *MANTRAS):
        assert entry.get("name")
        assert entry.get("purpose")
        assert entry.get("use")
        assert entry.get("process")


def test_remedy_catalogue_search_is_wired_to_name_and_guidance_fields():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    section = source.split("def _open_remedy_catalog", 1)[1].split("def _open_exhaustive_mantra_table", 1)[0]
    assert 'hint_text="Search by name, purpose or traditional usage"' in section
    assert 'search.bind(text=filter_catalog)' in section
    assert '("name", "purpose", "use", "process", "sanskrit",' in section
