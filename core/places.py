"""Online birthplace lookup and local-time conversion for JyotiSangam."""
import http.client
import json
import re
import ssl
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

NOMINATIM_HOST = "nominatim.openstreetmap.org"
USER_AGENT = "JyotiSangam/0.3 (Android place lookup)"
MAX_PLACE_LENGTH = 200
MAX_RESPONSE_BYTES = 1_000_000


def _online_lookup(place, timeout=8):
    """Query a fixed HTTPS endpoint and validate the bounded JSON response."""
    params = urlencode({"q": place, "format": "jsonv2", "limit": 1})
    connection = http.client.HTTPSConnection(
        NOMINATIM_HOST, timeout=timeout, context=ssl.create_default_context()
    )
    try:
        connection.request(
            "GET", "/search?" + params,
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        )
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f"Place service returned HTTP {response.status}.")
        content_type = (response.getheader("Content-Type") or "").split(";", 1)[0].strip().lower()
        if content_type != "application/json":
            raise ValueError("Place service returned an unexpected content type.")
        body = response.read(MAX_RESPONSE_BYTES + 1)
        if len(body) > MAX_RESPONSE_BYTES:
            raise ValueError("Place service response exceeded the permitted size.")
        rows = json.loads(body.decode("utf-8"))
    finally:
        connection.close()

    if not isinstance(rows, list) or not rows:
        raise ValueError("Online place lookup found no matching location.")
    row = rows[0]
    if not isinstance(row, dict):
        raise ValueError("Place service returned an invalid result.")
    try:
        lat, lon = float(row["lat"]), float(row["lon"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("Place service returned invalid coordinates.") from exc
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("Place service returned coordinates outside valid ranges.")
    return lat, lon, str(row.get("display_name") or place)[:300]


def geocode(place):
    """Always require a live online lookup; never use cache or manual fallback."""
    if not isinstance(place, str) or not place.strip():
        raise ValueError("Enter a birth place to continue.")
    query = place.strip()
    if len(query) > MAX_PLACE_LENGTH or any(ord(char) < 32 for char in query):
        raise ValueError("Place names must be 200 characters or fewer and contain no control characters.")
    if re.fullmatch(r"\s*-?\d+(?:\.\d+)?\s*[,; ]\s*-?\d+(?:\.\d+)?\s*", query):
        raise ValueError("Online-only mode requires a place name; manual coordinates are disabled for now.")
    try:
        return _online_lookup(query)
    except Exception as exc:
        raise ValueError(
            "Internet connection is required for place lookup. Check mobile data or Wi-Fi and try again. "
            f"Details: {str(exc)[:100]}"
        ) from exc


def local_to_utc(date_text, time_text, lat, lon, place, utc_offset_hours=None):
    """Convert local birth time to UTC; offline mode may supply a fixed offset."""
    try:
        local = datetime.strptime(date_text + " " + time_text, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        local = datetime.strptime(date_text + " " + time_text, "%Y-%m-%d %H:%M")
    if utc_offset_hours is not None:
        return (local - timedelta(hours=float(utc_offset_hours))).replace(tzinfo=timezone.utc)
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


def resolve_birthplace(place, mode="Online"):
    """Resolve a birthplace online by default, with transparent offline fallback.

    Returns (latitude, longitude, display_name, utc_offset_hours, resolved_mode,
    fallback_reason). The UTC offset is None for a successful online lookup.
    """
    from core.offline_places import offline_geocode
    if mode == "Offline":
        lat, lon, label, offset = offline_geocode(place)
        return lat, lon, label, offset, "Offline", None
    try:
        lat, lon, label = geocode(place)
        return lat, lon, label, None, "Online", None
    except Exception as online_error:
        try:
            lat, lon, label, offset = offline_geocode(place)
            return lat, lon, label, offset, "Offline (automatic fallback)", str(online_error)[:160]
        except Exception as offline_error:
            raise ValueError(
                "Online lookup failed and offline fallback could not resolve this place. "
                "Select Offline mode and enter a supported city or coordinates. "
                f"Online: {online_error}; Offline: {offline_error}"
            ) from offline_error
