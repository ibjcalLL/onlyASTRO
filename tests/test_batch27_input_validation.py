"""Batch 27: reject unsafe and malformed birthplace search inputs."""
import pytest
from core.places import resolve_timezone_id, search_birthplaces_online

@pytest.mark.parametrize("query", [None,"","  ","Ko","22.5,88.3","x"*201,"Bad\nPlace"])
def test_worldwide_search_rejects_invalid_queries(query):
    with pytest.raises(ValueError):
        search_birthplaces_online(query)

@pytest.mark.parametrize("lat,lon", [(True,88.0),(22.0,False),(float("nan"),88.0),(float("inf"),88.0),(91.0,0.0),(0.0,181.0)])
def test_timezone_resolution_rejects_invalid_coordinates(lat,lon):
    with pytest.raises(ValueError):
        resolve_timezone_id(lat,lon,timezone_id="Asia/Kolkata")
