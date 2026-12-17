"""Offline-only place resolution for the first Android stability build.

No network libraries or internet access are required. Places are resolved from
manual coordinates or a location cache created/imported on the device.
"""
import json
import os
import re
from datetime import datetime, timedelta, timezone

MODES = ("offline",)


def _manual_coordinates(place):
    match = re.fullmatch(r"\\s*(-?\\d{1,2}(?:\\.\\d+)?)\\s*[,; ]\\s*(-?\\d{1,3}(?:\\.\\d+)?)\\s*", place)
    if not match:
        return None
    lat, lon = map(float, match.groups())
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("Coordinates must be latitude -90..90 and longitude -180..180.")
    return lat, lon, f"Manual coordinates ({lat:.5f}, {lon:.5f})"


def _read_cache(cache_path):
    if not cache_path or not os.path.isfile(cache_path):
        return {}
    try:
        with open(cache_path, encoding="utf-8") as handle:
            value = json.load(handle)
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError, TypeError):
        return {}


def geocode(place, mode="offline", cache_path=None):
    """Resolve only from manual coordinates or the local cache; never access network."""
    if mode != "offline":
        raise ValueError("This stability build is offline-only. Hybrid and online modes will be added after device launch testing.")
    if not isinstance(place, str) or not place.strip():
        raise ValueError("Enter a saved place or coordinates as latitude,longitude.")
    query = place.strip()
    manual = _manual_coordinates(query)
    if manual:
        return manual
    key = " ".join(query.casefold().split())
    cached = _read_cache(cache_path).get(key)
    if isinstance(cached, dict):
        try:
            lat, lon = float(cached["lat"]), float(cached["lon"])
            if -90 <= lat <= 90 and -180 <= lon <= 180:
                return lat, lon, str(cached.get("label") or query)
        except (KeyError, TypeError, ValueError):
            pass
    raise ValueError("This place is not saved on this device. Enter coordinates as latitude,longitude (for example 22.5726,88.3639).")


def local_to_utc(date_text, time_text, lat, lon, place):
    local = datetime.strptime(date_text + " " + time_text, "%Y-%m-%d %H:%M")
    try:
        from zoneinfo import ZoneInfo
        from timezonefinder import TimezoneFinder
        zone = TimezoneFinder().timezone_at(lat=lat, lng=lon)
        if zone:
            return local.replace(tzinfo=ZoneInfo(zone)).astimezone(timezone.utc)
    except Exception:
        pass
    if any(x in place.lower() for x in ("india", "kolkata", "mumbai", "delhi", "chennai", "bengaluru", "hyderabad")):
        return (local - timedelta(hours=5, minutes=30)).replace(tzinfo=timezone.utc)
    return (local - timedelta(hours=max(-12, min(14, round(lon / 15))))).replace(tzinfo=timezone.utc)
