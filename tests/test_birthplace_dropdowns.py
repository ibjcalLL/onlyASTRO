"""Tests for Census town/village State → District → Birthplace selectors."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from core import places

_ORIGINAL_CONNECT = sqlite3.connect


class BirthplaceDropdownTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.database = Path(self.temp.name) / "india_birthplaces.db"
        db = _ORIGINAL_CONNECT(self.database)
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
        db.commit()
        db.close()
        self.db_patch = patch("core.places.sqlite3.connect", side_effect=self._connect)
        self.db_patch.start()
        self.addCleanup(self.db_patch.stop)

    def tearDown(self):
        self.temp.cleanup()

    def _connect(self, *args, **kwargs):
        return _ORIGINAL_CONNECT(self.database)

    def test_states_are_distinct_and_sorted(self):
        with patch.object(Path, "is_file", return_value=True):
            self.assertEqual(
                places.list_indian_birthplace_states(), ("Delhi", "West Bengal")
            )

    def test_districts_are_filtered_by_state(self):
        with patch.object(Path, "is_file", return_value=True):
            self.assertEqual(
                places.list_indian_birthplace_districts("West Bengal"),
                ("Kolkata", "Nadia"),
            )

    def test_missing_census_database_returns_empty_options_safely(self):
        with patch.object(Path, "is_file", return_value=False):
            self.assertEqual(places.list_indian_birthplace_states(), ())
            self.assertEqual(places.list_indian_birthplace_districts("West Bengal"), ())
            self.assertEqual(places.list_indian_birthplaces("West Bengal", "Kolkata"), ())

    def test_birthplaces_are_census_towns_and_villages(self):
        with patch.object(Path, "is_file", return_value=True):
            self.assertEqual(
                places.list_indian_birthplaces("West Bengal", "Kolkata"),
                (
                    "Bally (Village), Kolkata, West Bengal, India",
                    "Kolkata (Town), Kolkata, West Bengal, India",
                ),
            )
            self.assertEqual(
                places.list_indian_birthplaces("Delhi", "New Delhi"),
                ("New Delhi (Town), New Delhi, Delhi, India",),
            )


if __name__ == "__main__":
    unittest.main()
