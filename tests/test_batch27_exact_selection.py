"""Batch 27: cached coordinates must be tied to the exact selected label."""
from unittest.mock import patch
import pytest
from core.places import resolve_birthplace

def test_exact_candidate_is_reused_without_network():
    candidate = {"display_name":"Kolkata, West Bengal, India","lat":22.5726,"lon":88.3639}
    with patch("core.places.search_birthplaces_online") as search:
        result = resolve_birthplace(candidate["display_name"], selected=candidate)
    assert result == (22.5726, 88.3639, candidate["display_name"])
    search.assert_not_called()

def test_changed_text_does_not_reuse_previous_coordinates():
    old = {"display_name":"Kolkata, India","lat":22.5726,"lon":88.3639}
    fresh = {"display_name":"Howrah, West Bengal, India","lat":22.5958,"lon":88.2636}
    with patch("core.places.search_birthplaces_online", return_value=(fresh,)) as search:
        result = resolve_birthplace(fresh["display_name"], selected=old)
    assert result == (fresh["lat"], fresh["lon"], fresh["display_name"])
    search.assert_called_once_with(fresh["display_name"], limit=8)

def test_ambiguous_search_requires_exact_selection():
    candidates = (
        {"display_name":"Springfield, Illinois, USA","lat":39.78,"lon":-89.65},
        {"display_name":"Springfield, Massachusetts, USA","lat":42.10,"lon":-72.59},
    )
    with patch("core.places.search_birthplaces_online", return_value=candidates):
        with pytest.raises(ValueError, match="More than one place"):
            resolve_birthplace("Springfield, USA")
