"""Batch 27: verify offline timezone polygons are preferred when installed."""
import sys
import types
from unittest.mock import patch
from core.places import resolve_timezone_id

def test_installed_timezonefinder_is_used_without_network_lookup():
    module = types.ModuleType("timezonefinder")
    class TimezoneFinder:
        def timezone_at(self, *, lat, lng):
            assert (lat, lng) == (22.5726, 88.3639)
            return "Asia/Kolkata"
    module.TimezoneFinder = TimezoneFinder
    with patch.dict(sys.modules, {"timezonefinder": module}), patch("core.places._online_timezone_lookup") as online:
        assert resolve_timezone_id(22.5726, 88.3639) == "Asia/Kolkata"
    online.assert_not_called()

def test_offline_resolver_empty_result_uses_online_timezone_fallback():
    module = types.ModuleType("timezonefinder")
    class TimezoneFinder:
        def timezone_at(self, *, lat, lng):
            return None
    module.TimezoneFinder = TimezoneFinder
    with patch("core.places._TIMEZONE_FINDER", None), patch.dict(sys.modules, {"timezonefinder": module}), patch("core.places._online_timezone_lookup", return_value="Europe/Paris") as online:
        assert resolve_timezone_id(48.8566, 2.3522) == "Europe/Paris"
    online.assert_called_once_with(48.8566, 2.3522)

def test_missing_offline_resolver_uses_online_timezone_fallback():
    with patch("core.places._TIMEZONE_FINDER", None), patch.dict(sys.modules, {"timezonefinder": None}), patch("core.places._online_timezone_lookup", return_value="Asia/Tokyo") as online:
        assert resolve_timezone_id(35.6762, 139.6503) == "Asia/Tokyo"
    online.assert_called_once_with(35.6762, 139.6503)
