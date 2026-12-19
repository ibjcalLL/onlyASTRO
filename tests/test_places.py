import unittest
from unittest.mock import patch

import core.places as places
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


class OnlineOnlyLocationTests(unittest.TestCase):
    @patch("core.places._online_lookup", return_value=(22.5726, 88.3639, "Kolkata, India"))
    def test_place_always_uses_live_online_lookup(self, lookup):
        result = geocode("Kolkata, India")
        lookup.assert_called_once_with("Kolkata, India")
        self.assertEqual(result[:2], (22.5726, 88.3639))

    @patch("core.places._online_lookup", side_effect=TimeoutError("network unavailable"))
    def test_lookup_failure_is_reported(self, lookup):
        with self.assertRaisesRegex(ValueError, "Internet connection is required"):
            geocode("Kolkata, India")

    @patch("core.places._online_lookup")
    def test_coordinate_pair_is_rejected_as_place_name(self, lookup):
        with self.assertRaisesRegex(ValueError, "Enter a named birthplace rather than a coordinate pair"):
            geocode("22.5726,88.3639")
        lookup.assert_not_called()

    @patch("core.places._online_lookup")
    def test_empty_and_overlong_places_are_rejected(self, lookup):
        with self.assertRaisesRegex(ValueError, "birth place"):
            geocode(" ")
        with self.assertRaisesRegex(ValueError, "200 characters"):
            geocode("x" * 201)
        lookup.assert_not_called()

    def test_https_lookup_uses_fixed_host_and_validates_json(self):
        response = FakeResponse(b'[{"lat":"22.5726","lon":"88.3639","display_name":"Kolkata, India"}]')
        connection = FakeHTTPSConnection(response)
        with patch("core.places.http.client.HTTPSConnection", return_value=connection) as factory:
            result = _online_lookup("Kolkata, India")
        self.assertEqual(factory.call_args.args[0], "nominatim.openstreetmap.org")
        self.assertEqual(connection.request_args[0], "GET")
        self.assertEqual(connection.request_args[2]["Accept"], "application/json")
        self.assertEqual(result[:2], (22.5726, 88.3639))
        self.assertTrue(connection.closed)

    def test_https_lookup_rejects_non_200(self):
        connection = FakeHTTPSConnection(FakeResponse(b"{}", status=302))
        with patch("core.places.http.client.HTTPSConnection", return_value=connection):
            with self.assertRaisesRegex(ValueError, "HTTP 302"):
                _online_lookup("Kolkata")

    def test_https_lookup_rejects_wrong_content_type(self):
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


def test_reverse_geocode_validates_coordinates_and_returns_readable_label(monkeypatch):
    import core.places as places

    class Response:
        status = 200
        def getheader(self, name):
            return "application/json"
        def read(self, size):
            return b'{"address":{"city":"Kolkata","state":"West Bengal","country":"India"}}'

    class Connection:
        def __init__(self, *args, **kwargs):
            pass
        def request(self, *args, **kwargs):
            pass
        def getresponse(self):
            return Response()
        def close(self):
            pass

    monkeypatch.setattr(places.http.client, "HTTPSConnection", Connection)
    assert places.reverse_geocode(22.5726, 88.3639) == "Kolkata, West Bengal, India"
    import pytest
    with pytest.raises(ValueError):
        places.reverse_geocode(120, 200)



def test_list_indian_birthplaces_uses_census_settlements(tmp_path, monkeypatch):
    import sqlite3
    import core.places as places

    database = tmp_path / "india_birthplaces.db"
    with sqlite3.connect(database) as db:
        db.execute(
            "CREATE TABLE settlements "
            "(state_name TEXT, district_name TEXT, place_name TEXT, "
            "place_type TEXT, location_code TEXT)"
        )
        db.executemany(
            "INSERT INTO settlements VALUES (?, ?, ?, ?, ?)",
            [
                ("West Bengal", "Kolkata", "Kolkata", "Town", "800001"),
                ("West Bengal", "Kolkata", "Bally", "Village", "123456"),
                ("West Bengal", "Howrah", "Howrah", "Town", "800002"),
            ],
        )
    monkeypatch.setattr(places, "__file__", str(tmp_path / "core" / "places.py"))
    (tmp_path / "assets" / "db").mkdir(parents=True)
    (tmp_path / "assets" / "db" / "india_birthplaces.db").write_bytes(database.read_bytes())

    assert places.list_indian_birthplaces("West Bengal", "Kolkata") == (
        "Bally (Village), Kolkata, West Bengal, India",
        "Kolkata (Town), Kolkata, West Bengal, India",
    )
    assert places.list_indian_birthplaces("", "Kolkata") == ()
