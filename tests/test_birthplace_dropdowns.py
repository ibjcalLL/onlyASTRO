"""Tests for the single searchable Census birthplace dropdown."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from core import places


_ORIGINAL_CONNECT = sqlite3.connect


class FlatBirthplaceDropdownTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.database = Path(self.temp.name) / "india_birthplaces.db"
        with _ORIGINAL_CONNECT(self.database) as db:
            db.execute(
                "CREATE TABLE settlements "
                "(state_name TEXT, district_name TEXT, place_name TEXT, "
                "place_type TEXT, location_code TEXT)"
            )
            db.executemany("INSERT INTO settlements VALUES (?, ?, ?, ?, ?)", [
                ("West Bengal", "Kolkata", "Kolkata", "Town", "800001"),
                ("West Bengal", "Kolkata", "Bally", "Village", "123456"),
                ("West Bengal", "Nadia", "Krishnanagar", "Town", "800002"),
                ("Delhi", "New Delhi", "New Delhi", "Town", "800003"),
            ])
            db.execute(
                "CREATE INDEX idx_settlements_place "
                "ON settlements(place_name COLLATE NOCASE)"
            )
        self.patch = patch("core.places._birthplace_database", return_value=self.database)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def tearDown(self):
        self.temp.cleanup()

    def test_flat_list_has_no_state_or_district_selection_step(self):
        self.assertEqual(
            places.list_indian_birthplaces(),
            (
                "Bally (Village), Kolkata, West Bengal, India",
                "Kolkata (Town), Kolkata, West Bengal, India",
                "Krishnanagar (Town), Nadia, West Bengal, India",
                "New Delhi (Town), New Delhi, Delhi, India",
            ),
        )

    def test_prefix_search_returns_matching_places(self):
        self.assertEqual(
            places.list_indian_birthplaces("kol"),
            ("Kolkata (Town), Kolkata, West Bengal, India",),
        )

    def test_result_limit_is_bounded(self):
        self.assertEqual(len(places.list_indian_birthplaces("", limit=2)), 2)
        self.assertEqual(len(places.list_indian_birthplaces("", limit=1000)), 4)

    def test_missing_database_returns_empty_options(self):
        with patch("core.places._birthplace_database", return_value=self.database.parent / "missing.db"):
            self.assertEqual(places.list_indian_birthplaces(), ())


if __name__ == "__main__":
    unittest.main()
