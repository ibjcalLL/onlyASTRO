"""Batch 27: network failures must return actionable errors, never guessed data."""
from unittest.mock import patch
import pytest
from core.places import geocode, resolve_timezone_id

def test_geocode_timeout_returns_actionable_error():
    with patch("core.places._online_lookup", side_effect=TimeoutError("timeout")):
        with pytest.raises(ValueError, match="Internet connection is required"):
            geocode("Kolkata, India")

def test_timezone_provider_failure_does_not_guess_from_longitude():
    with patch("core.places._online_timezone_lookup", side_effect=TimeoutError("timeout")), patch.dict("sys.modules", {"timezonefinder": None}):
        with pytest.raises(ValueError, match="Could not determine the IANA timezone"):
            resolve_timezone_id(22.5726, 88.3639)

def test_timezone_provider_error_is_not_silently_accepted():
    with patch("core.places._TIMEZONE_FINDER", None), patch.dict("sys.modules", {"timezonefinder": None}), patch("core.places._online_timezone_lookup", side_effect=ValueError("HTTP 503")):
        with pytest.raises(ValueError, match="Could not determine the IANA timezone"):
            resolve_timezone_id(22.5726, 88.3639)
