import json
import os
import tempfile
import unittest
from unittest.mock import patch

from core.places import geocode, _online_lookup


class FakeResponse:
    def __init__(self, payload, status=200, content_type="application/json; charset=utf-8"):
        self.payload = payload
        self.status = status
        self.content_type = content_type

    def getheader(self, name):
        return self.content_type if name.lower() == "content-type" else None

    def read(self, size=-1):
        return self.payload[:size]


class FakeHTTPSConnection:
    def __init__(self, response):
        self.response = response
        self.request_args = None
        self.closed = False

    def request(self, method, path, headers=None):
        self.request_args = (method, path, headers or {})

    def getresponse(self):
        return self.response

    def close(self):
        self.closed = True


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
            with self.subTest(mode=mode), patch("core.places.http.client.HTTPSConnection") as connection:
                lat, lon, _ = geocode("22.5726, 88.3639", mode=mode, cache_path=self.cache)
                self.assertAlmostEqual(lat, 22.5726)
                self.assertAlmostEqual(lon, 88.3639)
                connection.assert_not_called()

    def test_offline_mode_uses_saved_location_without_network(self):
        self.write_cache()
        with patch("core.places.http.client.HTTPSConnection") as connection:
            self.assertEqual(geocode("Kolkata, India", "offline", self.cache),
                             (22.5726, 88.3639, "Kolkata, India"))
            connection.assert_not_called()

    def test_hybrid_prefers_cache_without_network(self):
        self.write_cache()
        with patch("core.places.http.client.HTTPSConnection") as connection:
            self.assertEqual(geocode("Kolkata, India", "hybrid", self.cache)[0:2],
                             (22.5726, 88.3639))
            connection.assert_not_called()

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

    def test_rejects_overlong_place_input(self):
        with self.assertRaisesRegex(ValueError, "200 characters"):
            geocode("x" * 201, "offline", self.cache)

    def test_https_lookup_uses_fixed_host_and_validates_json(self):
        payload = b'[{"lat":"22.5726","lon":"88.3639","display_name":"Kolkata, India"}]'
        response = FakeResponse(payload)
        connection = FakeHTTPSConnection(response)
        with patch("core.places.http.client.HTTPSConnection", return_value=connection) as factory:
            result = _online_lookup("Kolkata, India")
        factory.assert_called_once()
        self.assertEqual(factory.call_args.args[0], "nominatim.openstreetmap.org")
        self.assertEqual(connection.request_args[0], "GET")
        self.assertTrue(connection.request_args[1].startswith("/search?"))
        self.assertEqual(connection.request_args[2]["Accept"], "application/json")
        self.assertEqual(result[:2], (22.5726, 88.3639))
        self.assertTrue(connection.closed)

    def test_https_lookup_rejects_non_200_status(self):
        connection = FakeHTTPSConnection(FakeResponse(b"{}", status=302))
        with patch("core.places.http.client.HTTPSConnection", return_value=connection):
            with self.assertRaisesRegex(ValueError, "HTTP 302"):
                _online_lookup("Kolkata")

    def test_https_lookup_rejects_unexpected_content_type(self):
        connection = FakeHTTPSConnection(FakeResponse(b"[]", content_type="text/html"))
        with patch("core.places.http.client.HTTPSConnection", return_value=connection):
            with self.assertRaisesRegex(ValueError, "content type"):
                _online_lookup("Kolkata")

    def test_https_lookup_rejects_oversized_response(self):
        connection = FakeHTTPSConnection(FakeResponse(b" " * 1_000_001))
        with patch("core.places.http.client.HTTPSConnection", return_value=connection):
            with self.assertRaisesRegex(ValueError, "exceeded"):
                _online_lookup("Kolkata")


if __name__ == "__main__":
    unittest.main()
