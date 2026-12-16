"""Nominatim place lookup; network is used only for geocoding."""
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

import requests

NOMINATIM_ENDPOINT = "https://nominatim.openstreetmap.org/search"
NOMINATIM_HEADERS = {
    "User-Agent": "JyotiSangam/0.1 birth-chart location lookup"
}


def geocode(place):
    """Resolve a human-entered place using the fixed HTTPS Nominatim endpoint."""
    if not isinstance(place, str) or not place.strip():
        raise ValueError("Enter a place name before searching.")

    # Keep the destination fixed; user input is sent only as an encoded query value.
    endpoint = urlparse(NOMINATIM_ENDPOINT)
    if endpoint.scheme != "https" or endpoint.hostname != "nominatim.openstreetmap.org":
        raise RuntimeError("Geocoding endpoint failed its security validation.")

    try:
        response = requests.get(
            NOMINATIM_ENDPOINT,
            params={"q": place.strip(), "format": "jsonv2", "limit": 1},
            headers=NOMINATIM_HEADERS,
            timeout=(5, 18),
            allow_redirects=False,
            verify=True,
        )
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as exc:
        raise ValueError("Place lookup is temporarily unavailable. Check your internet connection and try again.") from exc
    except ValueError as exc:
        if isinstance(exc, requests.exceptions.JSONDecodeError):
            raise ValueError("The place lookup service returned an invalid response.") from exc
        raise

    if not isinstance(data, list) or not data:
        raise ValueError("Place not found. Include city, region and country.")
    try:
        return float(data[0]["lat"]), float(data[0]["lon"]), data[0].get("display_name", place)
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("The place lookup service returned incomplete coordinates.") from exc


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
