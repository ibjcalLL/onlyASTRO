"""Batch 27: selected birthplace coordinates feed historical local-time conversion."""
from unittest.mock import patch
from core.places import local_to_utc, resolve_birthplace

def test_selected_birthplace_flows_to_historical_timezone_conversion():
    candidate = {"display_name":"Kolkata, West Bengal, India","lat":22.5726,"lon":88.3639}
    selected = resolve_birthplace(candidate["display_name"], selected=candidate)
    assert selected == (22.5726, 88.3639, candidate["display_name"])
    with patch("core.places.resolve_timezone_id", return_value="Asia/Kolkata") as resolver:
        utc_birth_time = local_to_utc("1900-01-01","12:00:00",selected[0],selected[1],selected[2])
    resolver.assert_called_once_with(22.5726,88.3639,timezone_id=None)
    assert utc_birth_time.isoformat() == "1900-01-01T06:38:50+00:00"

def test_changed_selection_cannot_reuse_old_coordinates():
    old = {"display_name":"Kolkata, India","lat":22.5726,"lon":88.3639}
    new = {"display_name":"Delhi, India","lat":28.6139,"lon":77.2090}
    with patch("core.places.search_birthplaces_online", return_value=(new,)):
        selected = resolve_birthplace("Delhi, India", selected=old)
    assert selected[:2] == (28.6139,77.2090)
