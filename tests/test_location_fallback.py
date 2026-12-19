import unittest
from unittest.mock import patch

from core.places import resolve_birthplace


class OnlineLocationTests(unittest.TestCase):
    def test_online_lookup_returns_coordinates(self):
        with patch("core.places.geocode", return_value=(22.57, 88.36, "Kolkata, India")):
            result = resolve_birthplace("Kolkata, India", "Online")
        self.assertEqual(result, (22.57, 88.36, "Kolkata, India", None, "Online", None))

    def test_online_failure_is_reported_without_offline_fallback(self):
        with patch("core.places.geocode", side_effect=OSError("network unavailable")):
            with self.assertRaisesRegex(OSError, "network unavailable"):
                resolve_birthplace("Burdwan, India", "Offline")

    def test_legacy_offline_mode_argument_is_ignored(self):
        with patch("core.places.geocode", return_value=(23.23, 87.86, "Burdwan, India")) as lookup:
            result = resolve_birthplace("Burdwan, India", "Offline")
        lookup.assert_called_once_with("Burdwan, India")
        self.assertEqual(result[4], "Online")


if __name__ == "__main__":
    unittest.main()
