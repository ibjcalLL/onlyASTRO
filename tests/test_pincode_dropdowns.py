"""Tests for cascading India State / District / PIN directory selectors."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from core import places

_ORIGINAL_CONNECT = sqlite3.connect


class PincodeDropdownTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.database = Path(self.temp.name) / "india_pincodes.db"
        db = _ORIGINAL_CONNECT(self.database)
        db.execute("CREATE TABLE post_offices (pincode TEXT, state_name TEXT, district TEXT)")
        db.executemany("INSERT INTO post_offices VALUES (?, ?, ?)", [
            ("700001", "WEST BENGAL", "KOLKATA"),
            ("700027", "WEST BENGAL", "KOLKATA"),
            ("721101", "WEST BENGAL", "PASCHIM MEDINIPUR"),
            ("110001", "DELHI", "NEW DELHI"),
        ])
        db.commit()
        db.close()
        self.path_patch = patch("core.places.Path", wraps=Path)
        self.path_patch.start()
        self.addCleanup(self.path_patch.stop)
        self.db_patch = patch("core.places.sqlite3.connect", side_effect=self._connect)
        self.db_patch.start()
        self.addCleanup(self.db_patch.stop)

    def tearDown(self):
        self.temp.cleanup()

    def _connect(self, *args, **kwargs):
        return _ORIGINAL_CONNECT(self.database)

    def test_states_are_distinct_and_sorted(self):
        with patch.object(Path, "is_file", return_value=True):
            self.assertEqual(places.list_indian_pincode_states(), ("DELHI", "WEST BENGAL"))

    def test_districts_are_filtered_by_state(self):
        with patch.object(Path, "is_file", return_value=True):
            self.assertEqual(
                places.list_indian_pincode_districts("WEST BENGAL"),
                ("KOLKATA", "PASCHIM MEDINIPUR"),
            )

    def test_pin_codes_are_filtered_by_state_and_district(self):
        with patch.object(Path, "is_file", return_value=True):
            self.assertEqual(
                places.list_indian_pincode_codes("WEST BENGAL", "KOLKATA"),
                ("700001", "700027"),
            )
            self.assertEqual(
                places.list_indian_pincode_codes("DELHI", "NEW DELHI"),
                ("110001",),
            )


if __name__ == "__main__":
    unittest.main()
