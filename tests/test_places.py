import json
import os
import tempfile
import unittest
from unittest.mock import patch

from core.places import geocode


class LocationModeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.cache = os.path.join(self.temp.name, "locations.json")

    def tearDown(self):
        self.temp.cleanup()

    def test_manual_coordinates_work_offline(self):
        lat, lon, label = geocode("22.5726, 88.3639", mode="offline", cache_path=self.cache)
        self.assertAlmostEqual(lat, 22.5726)
        self.assertAlmostEqual(lon, 88.3639)
        self.assertIn("Manual coordinates", label)

    def test_offline_mode_uses_saved_location(self):
        with open(self.cache, "w", encoding="utf-8") as handle:
            json.dump({"kolkata, india": {"lat": 22.5726, "lon": 88.3639, "label": "Kolkata, India"}}, handle)
        result = geocode("Kolkata, India", mode="offline", cache_path=self.cache)
        self.assertEqual(result, (22.5726, 88.3639, "Kolkata, India"))

    def test_offline_unknown_place_explains_manual_coordinates(self):
        with self.assertRaisesRegex(ValueError, "enter coordinates"):
            geocode("Unknown City", mode="offline", cache_path=self.cache)

    @patch("core.places.requests.get")
    def test_online_failure_falls_back_to_saved_location(self, get):
        import requests
        get.side_effect = requests.ConnectionError("offline")
        with open(self.cache, "w", encoding="utf-8") as handle:
            json.dump({"kolkata, india": {"lat": 22.5726, "lon": 88.3639, "label": "Kolkata, India"}}, handle)
        result = geocode("Kolkata, India", mode="online", cache_path=self.cache)
        self.assertEqual(result, (22.5726, 88.3639, "Kolkata, India"))

    @patch("core.places.requests.get")
    def test_online_success_saves_location_for_future_offline_use(self, get):
        response = get.return_value
        response.json.return_value = [{"lat": "22.5726", "lon": "88.3639", "display_name": "Kolkata, India"}]
        response.raise_for_status.return_value = None
        result = geocode("Kolkata, India", mode="online", cache_path=self.cache)
        self.assertEqual(result, (22.5726, 88.3639, "Kolkata, India"))
        self.assertTrue(os.path.isfile(self.cache))
        self.assertEqual(geocode("Kolkata, India", mode="offline", cache_path=self.cache), result)


if __name__ == "__main__":
    unittest.main()
