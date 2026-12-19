"""Tests for the State / District / Birthplace locality selectors."""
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
        self.database = Path(self.temp.name) / "india_pincodes.db"
        db = _ORIGINAL_CONNECT(self.database)
        db.execute(
            "CREATE TABLE post_offices "
            "(pincode TEXT, office_name TEXT, state_name TEXT, district TEXT)"
        )
        db.executemany("INSERT INTO post_offices VALUES (?, ?, ?, ?)", [
            ("700001", "Kolkata G.P.O.", "WEST BENGAL", "KOLKATA"),
            ("700027", "Alipore", "WEST BENGAL", "KOLKATA"),
            ("721101", "Midnapore", "WEST BENGAL", "PASCHIM MEDINIPUR"),
            ("110001", "New Delhi G.P.O.", "DELHI", "NEW DELHI"),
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
                places.list_indian_pincode_states(), ("DELHI", "WEST BENGAL")
            )

    def test_districts_are_filtered_by_state(self):
        with patch.object(Path, "is_file", return_value=True):
            self.assertEqual(
                places.list_indian_pincode_districts("WEST BENGAL"),
                ("KOLKATA", "PASCHIM MEDINIPUR"),
            )

    def test_birthplaces_are_filtered_by_state_and_district(self):
        with patch.object(Path, "is_file", return_value=True):
            self.assertEqual(
                places.list_indian_birthplaces("WEST BENGAL", "KOLKATA"),
                (
                    "Alipore, KOLKATA, WEST BENGAL, India",
                    "Kolkata G.P.O., KOLKATA, WEST BENGAL, India",
                ),
            )
            self.assertEqual(
                places.list_indian_birthplaces("DELHI", "NEW DELHI"),
                ("New Delhi G.P.O., NEW DELHI, DELHI, India",),
            )


if __name__ == "__main__":
    unittest.main()
