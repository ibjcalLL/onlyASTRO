from core.remedy_catalog_search import search_remedy_entries


def test_empty_query_returns_all_entries_without_mutating_catalogues():
    yantras = [{"name": "Sri Yantra"}]
    mantras = [{"name": "Gayatri Mantra"}]
    result = search_remedy_entries("  ", yantras, mantras)
    assert result == {"yantras": yantras, "mantras": mantras}
    assert result["yantras"] is not yantras
    assert result["mantras"] is not mantras


def test_search_is_case_insensitive_and_matches_all_text_fields():
    yantras = [{"name": "Sri Yantra", "purpose": "Meditation"}]
    mantras = [{"name": "Gayatri Mantra", "language": "Sanskrit"}]
    result = search_remedy_entries(" SANSKRIT ", yantras, mantras)
    assert result == {"yantras": [], "mantras": mantras}


def test_non_mapping_entries_are_ignored_for_nonempty_query():
    result = search_remedy_entries("match", [None, "plain text"], [{"name": "Match"}])
    assert result == {"yantras": [], "mantras": [{"name": "Match"}]}
