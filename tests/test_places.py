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

    def write_cache(self, key="kolkata, india"):
        with open(self.cache, "w", encoding="utf-8") as handle:
            json.dump({key: {"lat": 22.5726, "lon": 88.3639, "label": "Kolkata, India"}}, handle)

    def test_manual_coordinates_work_in_every_mode_without_network(self):
        for mode in ("online", "hybrid", "offline"):
            with self.subTest(mode=mode), patch("core.places.urlopen") as open_url:
                lat, lon, _ = geocode("22.5726, 88.3639", mode=mode, cache_path=self.cache)
                self.assertAlmostEqual(lat, 22.5726)
                self.assertAlmostEqual(lon, 88.3639)
                open_url.assert_not_called()

    def test_offline_mode_uses_saved_location_without_network(self):
        self.write_cache()
        with patch("core.places.urlopen") as open_url:
            self.assertEqual(geocode("Kolkata, India", "offline", self.cache),
                             (22.5726, 88.3639, "Kolkata, India"))
            open_url.assert_not_called()

    def test_hybrid_prefers_cache_without_network(self):
        self.write_cache()
        with patch("core.places.urlopen") as open_url:
            self.assertEqual(geocode("Kolkata, India", "hybrid", self.cache)[0:2],
                             (22.5726, 88.3639))
            open_url.assert_not_called()

    @patch("core.places._online_lookup", return_value=(12.9, 77.6, "Bengaluru, India"))
    def test_online_lookup_saves_cache(self, lookup):
        result = geocode("Bengaluru, India", "online", self.cache)
        lookup.assert_called_once()
        self.assertEqual(result[0:2], (12.9, 77.6))
        self.assertEqual(geocode("Bengaluru, India", "offline", self.cache), result)

    @patch("core.places._online_lookup", side_effect=TimeoutError("network unavailable"))
    def test_online_falls_back_to_cached_place(self, lookup):
        self.write_cache()
        self.assertEqual(geocode("Kolkata, India", "online", self.cache),
                         (22.5726, 88.3639, "Kolkata, India"))

    @patch("core.places._online_lookup", side_effect=TimeoutError("network unavailable"))
    def test_online_without_cache_explains_manual_fallback(self, lookup):
        with self.assertRaisesRegex(ValueError, "enter latitude,longitude"):
            geocode("Unknown City", "online", self.cache)

    def test_unknown_offline_place_requires_coordinates_or_cache(self):
        with self.assertRaisesRegex(ValueError, "not saved"):
            geocode("Unknown City", "offline", self.cache)

    def test_invalid_coordinates_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "latitude"):
            geocode("99, 200", "offline", self.cache)

    def test_invalid_mode_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Choose Online"):
            geocode("Kolkata", "invalid", self.cache)


if __name__ == "__main__":
    unittest.main()
