import unittest
from unittest.mock import patch

from core.places import reverse_geocode


class FakeResponse:
    def __init__(self, payload, status=200, content_type="application/json"):
        self.payload = payload
        self.status = status
        self.content_type = content_type

    def getheader(self, name):
        return self.content_type if name.lower() == "content-type" else None

    def read(self, size=-1):
        return self.payload[:size]


class FakeConnection:
    def __init__(self, response):
        self.response = response
        self.closed = False
        self.request_args = None

    def request(self, method, path, headers=None):
        self.request_args = (method, path, headers or {})

    def getresponse(self):
        return self.response

    def close(self):
        self.closed = True


class ReverseGeocodeTests(unittest.TestCase):
    def _lookup(self, payload, status=200, content_type="application/json", lat=22.5726, lon=88.3639):
        connection = FakeConnection(FakeResponse(payload, status, content_type))
        with patch("core.places.http.client.HTTPSConnection", return_value=connection):
            result = reverse_geocode(lat, lon)
        self.assertTrue(connection.closed)
        self.assertEqual(connection.request_args[0], "GET")
        self.assertIn("/reverse?", connection.request_args[1])
        return result

    def test_prefers_nearest_settlement_then_state_and_country(self):
        result = self._lookup(
            b'{"address":{"town":"Burdwan","state":"West Bengal","country":"India"}}'
        )
        self.assertEqual(result, "Burdwan, West Bengal, India")

    def test_uses_display_name_when_address_components_are_missing(self):
        result = self._lookup(b'{"display_name":"A readable place, India"}')
        self.assertEqual(result, "A readable place, India")

    def test_rejects_invalid_coordinates(self):
        with self.assertRaisesRegex(ValueError, "outside valid ranges"):
            reverse_geocode(100, 200)

    def test_rejects_non_success_response(self):
        with self.assertRaisesRegex(ValueError, "HTTP 503"):
            self._lookup(b'{}', status=503)

    def test_rejects_non_json_response(self):
        with self.assertRaisesRegex(ValueError, "unexpected response"):
            self._lookup(b'<html/>', content_type="text/html")

    def test_rejects_result_without_readable_place(self):
        with self.assertRaisesRegex(ValueError, "No readable place name"):
            self._lookup(b'{"address":{}}')


if __name__ == "__main__":
    unittest.main()
