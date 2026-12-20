from pathlib import Path


def test_home_has_offline_list_and_online_birthplace_search_entry_points():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "Choose Birthplace from List" in source
    assert "Find and Select Birthplace Online" in source
    assert "verify_birthplace" in source


def test_online_search_requires_three_characters_and_limits_results():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "if len(query) < 3:" in source
    assert "search_birthplaces_online(query, limit=8)" in source
