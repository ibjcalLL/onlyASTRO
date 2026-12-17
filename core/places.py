"""Online, hybrid and offline place resolution with safe offline fallback."""
import json
import os
import re
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode
from urllib.request import Request, urlopen

MODES = ("online", "hybrid", "offline")
USER_AGENT = "JyotiSangam/0.2 (place lookup)"


def _manual_coordinates(place):
    match = re.fullmatch(r"\s*(-?\d{1,2}(?:\.\d+)?)\s*[,; ]\s*(-?\d{1,3}(?:\.\d+)?)\s*", place)
    if not match:
        return None
    lat, lon = map(float, match.groups())
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("Coordinates must be latitude -90..90 and longitude -180..180.")
    return lat, lon, f"Manual coordinates ({lat:.5f}, {lon:.5f})"


def _key(place):
    return " ".join(place.casefold().split())


def _read_cache(cache_path):
    if not cache_path or not os.path.isfile(cache_path):
        return {}
    try:
        with open(cache_path, encoding="utf-8") as handle:
            value = json.load(handle)
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError, TypeError):
        return {}


def _cached(place, cache_path):
    value = _read_cache(cache_path).get(_key(place))
    if isinstance(value, dict):
        try:
            lat, lon = float(value["lat"]), float(value["lon"])
            if -90 <= lat <= 90 and -180 <= lon <= 180:
                return lat, lon, str(value.get("label") or place)
        except (KeyError, TypeError, ValueError):
            pass
    return None


def _save_cache(place, result, cache_path):
    if not cache_path:
        return
    records = _read_cache(cache_path)
    lat, lon, label = result
    records[_key(place)] = {"lat": lat, "lon": lon, "label": label}
    folder = os.path.dirname(cache_path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    temporary = cache_path + ".tmp"
    with open(temporary, "w", encoding="utf-8") as handle:
        json.dump(records, handle, ensure_ascii=False, indent=2)
    os.replace(temporary, cache_path)


def _online_lookup(place, timeout=8):
    params = urlencode({"q": place, "format": "jsonv2", "limit": 1})
    request = Request(
        "https://nominatim.openstreetmap.org/search?" + params,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    with urlopen(request, timeout=timeout) as response:
        rows = json.loads(response.read().decode("utf-8"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("Online place lookup found no matching location.")
    row = rows[0]
    lat, lon = float(row["lat"]), float(row["lon"])
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("The online place service returned invalid coordinates.")
    return lat, lon, str(row.get("display_name") or place)


def geocode(place, mode="online", cache_path=None):
    """Resolve according to selected mode; online/hybrid safely fall back offline."""
    if mode not in MODES:
        raise ValueError("Choose Online, Hybrid or Offline location mode.")
    if not isinstance(place, str) or not place.strip():
        raise ValueError("Enter a saved place or coordinates as latitude,longitude.")
    query = place.strip()
    manual = _manual_coordinates(query)
    if manual:
        return manual

    cached = _cached(query, cache_path)
    if mode == "offline":
        if cached:
            return cached
        raise ValueError("This place is not saved on this device. Enter coordinates as latitude,longitude (for example 22.5726,88.3639).")
    if mode == "hybrid" and cached:
        return cached

    try:
        result = _online_lookup(query)
        _save_cache(query, result, cache_path)
        return result
    except Exception as network_error:
        if cached:
            return cached
        raise ValueError(
            "Online lookup is unavailable and this place is not cached. Connect to the internet once, save the place, or enter latitude,longitude. "
            f"Details: {str(network_error)[:100]}"
        ) from network_error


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
