import json
import os
import tempfile
import unittest
from unittest.mock import patch

from core.places import geocode


class OfflineLocationTests(unittest.TestCase):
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
        self.assertEqual(geocode("Kolkata, India", mode="offline", cache_path=self.cache),
                         (22.5726, 88.3639, "Kolkata, India"))

    def test_unknown_place_explains_coordinates(self):
        with self.assertRaisesRegex(ValueError, "Enter coordinates"):
            geocode("Unknown City", mode="offline", cache_path=self.cache)

    def test_online_and_hybrid_are_disabled_in_offline_build(self):
        for mode in ("online", "hybrid"):
            with self.assertRaisesRegex(ValueError, "offline-only"):
                geocode("Kolkata, India", mode=mode, cache_path=self.cache)

    def test_invalid_coordinates_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "latitude"):
            geocode("99, 200", mode="offline", cache_path=self.cache)

    @patch("socket.socket")
    def test_manual_coordinates_do_not_open_network_socket(self, socket):
        geocode("22.5726,88.3639", mode="offline", cache_path=self.cache)
        socket.assert_not_called()


if __name__ == "__main__":
    unittest.main()
