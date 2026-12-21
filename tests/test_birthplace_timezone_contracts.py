"""End-to-end contracts for birthplace selection and timezone resolution."""
import sqlite3
from pathlib import Path
from unittest.mock import patch

import pytest

from core import places


def _database(tmp_path):
    path = tmp_path / "india_birthplaces.db"
    with sqlite3.connect(path) as db:
        db.execute(
            """CREATE TABLE settlements (
                place_name TEXT, place_type TEXT, district_name TEXT, state_name TEXT
            )"""
        )
        db.executemany(
            "INSERT INTO settlements VALUES (?, ?, ?, ?)",
            [
                ("Kolkata", "City", "Kolkata", "West Bengal"),
                ("Kalna", "Town", "Purba Bardhaman", "West Bengal"),
                ("Kalna", "Town", "Other District", "West Bengal"),
                ("Delhi", "City", "New Delhi", "NCT of Delhi"),
            ],
        )
    return path


def test_indian_birthplace_lookup_is_local_read_only_bounded_and_sorted(tmp_path):
    database = _database(tmp_path)
    with patch.object(places, "_birthplace_database", return_value=database):
        results = places.list_indian_birthplaces("Kal", limit=2)
        assert len(results) == 2
        assert results[0].startswith("Kalna (Town)")
        assert all("West Bengal, India" in item for item in results)


def test_indian_birthplace_lookup_handles_missing_database(tmp_path):
    with patch.object(
        places, "_birthplace_database", return_value=tmp_path / "missing.db"
    ):
        assert places.list_indian_birthplaces("Kolkata") == ()


@pytest.mark.parametrize("limit", [0, -1, 1000, "invalid", None])
def test_indian_birthplace_limit_is_safely_normalized(tmp_path, limit):
    database = _database(tmp_path)
    with patch.object(places, "_birthplace_database", return_value=database):
        results = places.list_indian_birthplaces("", limit=limit)
    assert len(results) <= 100


def test_birthplace_coordinates_accept_valid_boundary_values():
    assert places.validate_birthplace_coordinates(-90, 180) == (-90.0, 180.0)
    assert places.validate_birthplace_coordinates(90, -180) == (90.0, -180.0)


@pytest.mark.parametrize(
    "latitude,longitude",
    [(91, 0), (-91, 0), (0, 181), (0, -181), (float("nan"), 0),
     (float("inf"), 0), (True, 10), (10, False), ("north", 10)],
)
def test_birthplace_coordinates_reject_invalid_values(latitude, longitude):
    with pytest.raises(ValueError):
        places.validate_birthplace_coordinates(latitude, longitude)


def test_timezone_resolution_uses_offline_polygon_when_available():
    class Finder:
        def timezone_at(self, *, lat, lng):
            assert (lat, lng) == (22.5726, 88.3639)
            return "Asia/Kolkata"

    with patch.dict("sys.modules", {"timezonefinder": type("M", (), {"TimezoneFinder": Finder})()}):
        with patch.object(places, "_TIMEZONE_FINDER", None):
            assert places.resolve_timezone_id(22.5726, 88.3639) == "Asia/Kolkata"


def test_timezone_resolution_uses_online_fallback_when_offline_data_missing():
    with patch.dict("sys.modules", {"timezonefinder": None}):
        with patch.object(places, "_online_timezone_lookup", return_value="Asia/Kolkata") as lookup:
            assert places.resolve_timezone_id(22.5726, 88.3639) == "Asia/Kolkata"
    lookup.assert_called_once_with(22.5726, 88.3639)


def test_explicit_timezone_is_validated_without_network_lookup():
    with patch.object(places, "_online_timezone_lookup") as lookup:
        assert places.resolve_timezone_id(22.5726, 88.3639, "Asia/Kolkata") == "Asia/Kolkata"
    lookup.assert_not_called()


def test_selected_birthplace_label_must_match_before_coordinates_are_reused():
    candidate = {"display_name": "Kolkata, India", "lat": 22.5726, "lon": 88.3639}
    with patch.object(
        places, "search_birthplaces_online",
        return_value=({"display_name": "Burdwan, India", "lat": 23.2, "lon": 87.1},),
    ) as lookup:
        result = places.resolve_birthplace("Burdwan, India", selected=candidate)
    lookup.assert_called_once_with("Burdwan, India", limit=8)
    assert result == (23.2, 87.1, "Burdwan, India")
