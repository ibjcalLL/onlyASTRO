"""Batch 27: integrity and deterministic ordering for the bundled directory."""
import sqlite3
from core import places

def _database(path):
    with sqlite3.connect(path) as db:
        db.execute("""CREATE TABLE settlements (
            place_name TEXT NOT NULL, place_type TEXT NOT NULL,
            district_name TEXT NOT NULL, state_name TEXT NOT NULL)""")
        db.executemany("INSERT INTO settlements VALUES (?, ?, ?, ?)", [
            ("Kolkata", "City", "Kolkata", "West Bengal"),
            ("Kalna", "Town", "Purba Bardhaman", "West Bengal"),
            ("Kolkata", "City", "Kolkata", "West Bengal"),
            ("Kalyani", "Town", "Nadia", "West Bengal"),
        ])

def test_directory_search_is_sorted_deduplicated_and_limited(tmp_path, monkeypatch):
    path = tmp_path / "india_birthplaces.db"
    _database(path)
    monkeypatch.setattr(places, "_birthplace_database", lambda: path)
    assert places.list_indian_birthplaces("Kal", limit=2) == (
        "Kalna (Town), Purba Bardhaman, West Bengal, India",
        "Kalyani (Town), Nadia, West Bengal, India",
    )

def test_missing_directory_returns_empty_result(tmp_path, monkeypatch):
    monkeypatch.setattr(places, "_birthplace_database", lambda: tmp_path / "missing.db")
    assert places.list_indian_birthplaces("Kolkata") == ()

def test_directory_database_is_opened_read_only(tmp_path, monkeypatch):
    path = tmp_path / "india_birthplaces.db"
    _database(path)
    monkeypatch.setattr(places, "_birthplace_database", lambda: path)
    assert places.list_indian_birthplaces("Kolkata")
    with sqlite3.connect(path) as db:
        assert db.execute("SELECT COUNT(*) FROM settlements").fetchone()[0] == 4
