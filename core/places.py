"""Secure online geocoding with a private offline location cache and manual coordinates."""
import json
import os
import re
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

import requests

NOMINATIM_ENDPOINT = "https://nominatim.openstreetmap.org/search"
NOMINATIM_HEADERS = {"User-Agent": "JyotiSangam/0.2 birth-chart location lookup"}
MODES = ("online", "hybrid", "offline")


def _manual_coordinates(place):
    match = re.fullmatch(r"\s*(-?\d{1,2}(?:\.\d+)?)\s*[,; ]\s*(-?\d{1,3}(?:\.\d+)?)\s*", place)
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


def _write_cache(cache_path, cache):
    if not cache_path:
        return
    directory = os.path.dirname(cache_path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    temporary = cache_path + ".tmp"
    with open(temporary, "w", encoding="utf-8") as handle:
        json.dump(cache, handle, ensure_ascii=False, indent=2)
    os.replace(temporary, cache_path)


def geocode(place, mode="online", cache_path=None):
    """Resolve place online by default; hybrid/offline modes use a private cache."""
    if not isinstance(place, str) or not place.strip():
        raise ValueError("Enter a place name or latitude,longitude coordinates.")
    if mode not in MODES:
        raise ValueError("Choose Online, Hybrid or Offline location mode.")

    query = place.strip()
    manual = _manual_coordinates(query)
    if manual:
        return manual

    key = " ".join(query.casefold().split())
    cache = _read_cache(cache_path)
    cached = cache.get(key)
    if isinstance(cached, dict):
        try:
            lat, lon = float(cached["lat"]), float(cached["lon"])
            if -90 <= lat <= 90 and -180 <= lon <= 180:
                cached_result = (lat, lon, str(cached.get("label") or query))
            else:
                cached_result = None
        except (KeyError, TypeError, ValueError):
            cached_result = None
    else:
        cached_result = None

    if mode == "offline":
        if cached_result:
            return cached_result
        raise ValueError("Offline mode: this place is not saved on this device. Use a saved place or enter coordinates as latitude,longitude.")

    if mode == "hybrid" and cached_result:
        return cached_result

    endpoint = urlparse(NOMINATIM_ENDPOINT)
    if endpoint.scheme != "https" or endpoint.hostname != "nominatim.openstreetmap.org":
        raise RuntimeError("Geocoding endpoint failed its security validation.")
    try:
        response = requests.get(
            NOMINATIM_ENDPOINT,
            params={"q": query, "format": "jsonv2", "limit": 1},
            headers=NOMINATIM_HEADERS,
            timeout=(4, 10),
            allow_redirects=False,
            verify=True,
        )
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, list) or not data:
            raise ValueError("Place not found. Include city, region and country.")
        result = (float(data[0]["lat"]), float(data[0]["lon"]), data[0].get("display_name", query))
        if not (-90 <= result[0] <= 90 and -180 <= result[1] <= 180):
            raise ValueError("The place lookup service returned invalid coordinates.")
        cache[key] = {"lat": result[0], "lon": result[1], "label": result[2]}
        try:
            _write_cache(cache_path, cache)
        except OSError:
            pass
        return result
    except requests.RequestException as exc:
        if cached_result:
            return cached_result
        raise ValueError("Internet place lookup failed and no saved location exists. Switch to Offline and enter coordinates as latitude,longitude, or try Hybrid after saving this place online.") from exc
    except (KeyError, TypeError, requests.exceptions.JSONDecodeError) as exc:
        if cached_result:
            return cached_result
        raise ValueError("The place lookup service returned an invalid response.") from exc


def local_to_utc(date_text, time_text, lat, lon, place):
    from zoneinfo import ZoneInfo
    local = datetime.strptime(date_text + " " + time_text, "%Y-%m-%d %H:%M")
    try:
        from timezonefinder import TimezoneFinder
        zone = TimezoneFinder().timezone_at(lat=lat, lng=lon)
        if zone:
            return local.replace(tzinfo=ZoneInfo(zone)).astimezone(timezone.utc)
    except Exception:
        pass
    if any(x in place.lower() for x in ("india", "kolkata", "mumbai", "delhi", "chennai", "bengaluru", "hyderabad")):
        return (local - timedelta(hours=5, minutes=30)).replace(tzinfo=timezone.utc)
    return (local - timedelta(hours=max(-12, min(14, round(lon / 15))))).replace(tzinfo=timezone.utc)
