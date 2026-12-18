import unittest
from unittest.mock import patch

from core.places import resolve_birthplace


class LocationFallbackTests(unittest.TestCase):
    def test_online_is_used_when_lookup_succeeds(self):
        with patch("core.places.geocode", return_value=(22.57, 88.36, "Kolkata, India")):
            result = resolve_birthplace("Kolkata, India", "Online")
        self.assertEqual(result[:5], (22.57, 88.36, "Kolkata, India", None, "Online"))
        self.assertIsNone(result[5])

    def test_online_failure_automatically_falls_back_offline(self):
        with patch("core.places.geocode", side_effect=OSError("network unavailable")):
            result = resolve_birthplace("Kolkata, India", "Online")
        self.assertEqual(result[0:2], (22.5726, 88.3639))
        self.assertEqual(result[4], "Offline (automatic fallback)")
        self.assertIn("network unavailable", result[5])

    def test_explicit_offline_does_not_call_online(self):
        with patch("core.places.geocode", side_effect=AssertionError("online must not run")):
            result = resolve_birthplace("Kolkata, India", "Offline")
        self.assertEqual(result[4], "Offline")
        self.assertEqual(result[3], 5.5)

    def test_unknown_city_reports_both_resolution_failures(self):
        with patch("core.places.geocode", side_effect=OSError("offline network")):
            with self.assertRaisesRegex(ValueError, "offline fallback could not resolve"):
                resolve_birthplace("Unknown Town", "Online")


if __name__ == "__main__":
    unittest.main()
