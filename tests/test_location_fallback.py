import unittest
from unittest.mock import patch

from core.places import resolve_birthplace


class OnlineLocationTests(unittest.TestCase):
    def test_online_lookup_returns_coordinates_and_place_label(self):
        with patch("core.places.geocode", return_value=(22.57, 88.36, "Kolkata, India")):
            result = resolve_birthplace("Kolkata, India")
        self.assertEqual(result, (22.57, 88.36, "Kolkata, India"))

    def test_online_failure_is_reported_without_offline_fallback(self):
        with patch("core.places.geocode", side_effect=OSError("network unavailable")):
            with self.assertRaisesRegex(OSError, "network unavailable"):
                resolve_birthplace("Burdwan, India")


if __name__ == "__main__":
    unittest.main()
