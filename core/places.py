"""Online birthplace lookup and local-time conversion for JyotiSangam."""
import http.client
import json
import re
import sqlite3
from pathlib import Path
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



def reverse_geocode(lat, lon, timeout=10):
    """Convert a validated live device coordinate into a readable place label."""
    lat, lon = float(lat), float(lon)
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("Device returned coordinates outside valid ranges.")
    params = urlencode({"lat": f"{lat:.6f}", "lon": f"{lon:.6f}",
                        "format": "jsonv2", "zoom": 14, "addressdetails": 1})
    connection = http.client.HTTPSConnection(
        NOMINATIM_HOST, timeout=timeout, context=ssl.create_default_context()
    )
    try:
        connection.request(
            "GET", "/reverse?" + params,
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        )
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f"Reverse place service returned HTTP {response.status}.")
        content_type = (response.getheader("Content-Type") or "").split(";", 1)[0].strip().lower()
        if content_type != "application/json":
            raise ValueError("Reverse place service returned an unexpected response.")
        body = response.read(MAX_RESPONSE_BYTES + 1)
        if len(body) > MAX_RESPONSE_BYTES:
            raise ValueError("Reverse place response exceeded the permitted size.")
        result = json.loads(body.decode("utf-8"))
    finally:
        connection.close()
    if not isinstance(result, dict):
        raise ValueError("Reverse place service returned an invalid result.")
    address = result.get("address") or {}
    # Prefer the first populated settlement, then state and country.
    settlement = next((address.get(k) for k in
                       ("city", "town", "village", "municipality", "county") if address.get(k)), None)
    label = ", ".join(str(x) for x in (settlement, address.get("state"), address.get("country")) if x)
    label = label or str(result.get("display_name") or "").strip()
    if not label:
        raise ValueError("No readable place name was found for the current location.")
    return label[:300]



def geocode(place):
    """Resolve a named birthplace through the live place service."""
    if not isinstance(place, str) or not place.strip():
        raise ValueError("Enter a birth place to continue.")
    query = place.strip()
    if len(query) > MAX_PLACE_LENGTH or any(ord(char) < 32 for char in query):
        raise ValueError("Place names must be 200 characters or fewer and contain no control characters.")
    if re.fullmatch(r"\s*-?\d+(?:\.\d+)?\s*[,; ]\s*-?\d+(?:\.\d+)?\s*", query):
        raise ValueError("Enter a named birthplace rather than a coordinate pair.")
    try:
        return _online_lookup(query)
    except Exception as exc:
        raise ValueError(
            "Internet connection is required for place lookup. Check mobile data or Wi-Fi and try again. "
            f"Details: {str(exc)[:100]}"
        ) from exc


def local_to_utc(date_text, time_text, lat, lon, place, utc_offset_hours=None):
    """Convert a local birth time at resolved coordinates into UTC."""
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


def resolve_birthplace(place):
    """Resolve birthplace coordinates through the required online place service."""
    return geocode(place)



def list_indian_pincode_states():
    """Return distinct State / Union Territory names from the bundled directory."""
    database = Path(__file__).resolve().parent.parent / "assets" / "db" / "india_pincodes.db"
    if not database.is_file():
        return []
    with sqlite3.connect(f"file:{database}?mode=ro", uri=True, timeout=2) as db:
        return tuple(row[0] for row in db.execute(
            "SELECT DISTINCT state_name FROM post_offices WHERE state_name <> '' ORDER BY state_name"
        ))


def list_indian_pincode_districts(state):
    """Return districts for a selected State / Union Territory."""
    if not isinstance(state, str) or not state.strip():
        return []
    database = Path(__file__).resolve().parent.parent / "assets" / "db" / "india_pincodes.db"
    if not database.is_file():
        return []
    with sqlite3.connect(f"file:{database}?mode=ro", uri=True, timeout=2) as db:
        return tuple(row[0] for row in db.execute(
            "SELECT DISTINCT district FROM post_offices WHERE state_name = ? AND district <> '' ORDER BY district",
            (state.strip(),),
        ))


def list_indian_birthplaces(state, district):
    """Return distinct selectable locality names for a State and District.

    The bundled directory supplies names only. Coordinates are deliberately
    resolved by the live online geocoder after the user confirms a locality.
    """
    if (not isinstance(state, str) or not state.strip()
            or not isinstance(district, str) or not district.strip()):
        return ()
    database = Path(__file__).resolve().parent.parent / "assets" / "db" / "india_pincodes.db"
    if not database.is_file():
        return ()
    with sqlite3.connect(f"file:{database}?mode=ro", uri=True, timeout=2) as db:
        rows = db.execute(
            """SELECT DISTINCT office_name FROM post_offices
               WHERE state_name = ? AND district = ? AND office_name <> ''
               ORDER BY office_name""",
            (state.strip(), district.strip()),
        ).fetchall()
    return tuple(f"{row[0]}, {district.strip()}, {state.strip()}, India" for row in rows)


