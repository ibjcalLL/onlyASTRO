"""Batch 27: malformed worldwide geocoder results must not become candidates."""
import json
from unittest.mock import patch
import pytest
import core.places as places

class Response:
    status = 200
    def __init__(self, payload, content_type="application/json; charset=utf-8"):
        self.payload, self.content_type = payload, content_type
    def getheader(self, name): return self.content_type
    def read(self, size=-1): return self.payload[:size]

class Connection:
    def __init__(self, response): self.response = response
    def request(self, *args, **kwargs): pass
    def getresponse(self): return self.response
    def close(self): pass

def test_search_discards_invalid_coordinates_and_keeps_valid_candidates():
    payload = json.dumps([
        {"lat":"NaN","lon":"10","display_name":"Invalid"},
        {"lat":"91","lon":"10","display_name":"Out of range"},
        {"lat":"48.8566","lon":"2.3522","display_name":"Paris, France"},
    ]).encode()
    with patch("core.places.http.client.HTTPSConnection", return_value=Connection(Response(payload))):
        rows = places.search_birthplaces_online("Paris")
    assert len(rows) == 1 and rows[0]["display_name"] == "Paris, France"

def test_search_rejects_non_list_json():
    with patch("core.places.http.client.HTTPSConnection", return_value=Connection(Response(b'{"error":"bad"}'))):
        with pytest.raises(ValueError, match="invalid result list"):
            places.search_birthplaces_online("Paris")

def test_search_rejects_non_json_content_type():
    with patch("core.places.http.client.HTTPSConnection", return_value=Connection(Response(b"[]", "text/html"))):
        with pytest.raises(ValueError, match="content type"):
            places.search_birthplaces_online("Paris")

def test_search_caps_requested_candidate_count():
    payload = json.dumps([{"lat":"1","lon":"1","display_name":f"Place {i}"} for i in range(12)]).encode()
    with patch("core.places.http.client.HTTPSConnection", return_value=Connection(Response(payload))):
        rows = places.search_birthplaces_online("Place", limit=99)
    assert len(rows) == 8
