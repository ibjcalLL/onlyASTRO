import unittest
from unittest.mock import patch

import core.places as places
from core.places import geocode, _online_lookup, lookup_indian_pincode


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
    def test_pincode_office_label_is_cleaned_for_geocoding(self, lookup):
        self.assertEqual(
            places.normalize_pincode_place(
                "Kolkata G.P.O. (H.O.) — Delivery, KOLKATA, WEST BENGAL, India"
            ),
            "Kolkata G.P.O., KOLKATA, WEST BENGAL, India",
        )
        self.assertEqual(
            places.normalize_pincode_place("Alipore, West Bengal, India"),
            "Alipore, West Bengal, India",
        )
        lookup.assert_not_called()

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


    def test_indian_pincode_lookup_returns_unique_locality_labels(self):
        payload = (
            b'{"places":['
            b'{"place name":"Kolkata","state":"West Bengal"},'
            b'{"place name":"Kolkata","state":"West Bengal"},'
            b'{"place name":"Alipore","state":"West Bengal"}]}'
        )
        connection = FakeHTTPSConnection(FakeResponse(payload))
        with patch("core.places._bundled_pincode_lookup", return_value=None), patch("core.places.http.client.HTTPSConnection", return_value=connection) as factory:
            results = lookup_indian_pincode("700027")
        self.assertEqual(factory.call_args.args[0], "api.zippopotam.us")
        self.assertEqual(results, ["Alipore, West Bengal, India", "Kolkata, West Bengal, India"])
        self.assertTrue(connection.closed)

    def test_indian_pincode_lookup_rejects_invalid_codes_without_network(self):
        with patch("core.places._bundled_pincode_lookup", return_value=None), patch("core.places.http.client.HTTPSConnection") as factory:
            for pin in ("12345", "012345", "12A456", ""):
                with self.assertRaisesRegex(ValueError, "six-digit Indian PIN"):
                    lookup_indian_pincode(pin)
            factory.assert_not_called()

    def test_indian_pincode_lookup_reports_unknown_code(self):
        connection = FakeHTTPSConnection(FakeResponse(b"{}", status=404))
        with patch("core.places._bundled_pincode_lookup", return_value=None), patch("core.places.http.client.HTTPSConnection", return_value=connection):
            with self.assertRaisesRegex(ValueError, "No Indian postal locality"):
                lookup_indian_pincode("999999")


    def test_bundled_directory_is_used_when_present(self):
        with patch("core.places._bundled_pincode_lookup", return_value=[
            "Kolkata G.P.O., Kolkata, WEST BENGAL, India",
            "Alipore S.O., Kolkata, WEST BENGAL, India",
        ]) as local, patch("core.places.http.client.HTTPSConnection") as network:
            results = lookup_indian_pincode("700001")
        local.assert_called_once_with("700001")
        network.assert_not_called()
        self.assertEqual(len(results), 2)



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



def test_list_indian_birthplaces_returns_distinct_locality_names(tmp_path, monkeypatch):
    import sqlite3
    from pathlib import Path
    import core.places as places

    database = tmp_path / "india_pincodes.db"
    with sqlite3.connect(database) as db:
        db.execute(
            "CREATE TABLE post_offices (office_name TEXT, state_name TEXT, district TEXT)"
        )
        db.executemany(
            "INSERT INTO post_offices VALUES (?, ?, ?)",
            [
                ("Alipore", "West Bengal", "Kolkata"),
                ("Alipore", "West Bengal", "Kolkata"),
                ("Ballygunge", "West Bengal", "Kolkata"),
                ("Howrah", "West Bengal", "Howrah"),
            ],
        )
    monkeypatch.setattr(
        places, "__file__", str(tmp_path / "core" / "places.py")
    )
    (tmp_path / "assets" / "db").mkdir(parents=True)
    (tmp_path / "assets" / "db" / "india_pincodes.db").write_bytes(database.read_bytes())

    assert places.list_indian_birthplaces("West Bengal", "Kolkata") == (
        "Alipore, Kolkata, West Bengal, India",
        "Ballygunge, Kolkata, West Bengal, India",
    )
    assert places.list_indian_birthplaces("", "Kolkata") == ()
