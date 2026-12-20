"""Batch 27: representative historical timezone conversions."""
from core.places import local_to_utc

def test_kolkata_historical_local_mean_time_is_preserved():
    result = local_to_utc("1880-01-01","12:00",22.5726,88.3639,"Kolkata",timezone_id="Asia/Kolkata")
    assert result.isoformat() == "1880-01-01T06:08:40+00:00"

def test_london_historical_local_time_uses_iana_transition_history():
    result = local_to_utc("1900-01-01","12:00",51.5072,-0.1276,"London",timezone_id="Europe/London")
    assert result.isoformat() == "1900-01-01T12:00:00+00:00"

def test_nepal_historical_offset_is_not_rounded_to_whole_hours():
    result = local_to_utc("1900-01-01","12:00",27.7172,85.3240,"Kathmandu",timezone_id="Asia/Kathmandu")
    assert result.isoformat() == "1900-01-01T06:18:44+00:00"
