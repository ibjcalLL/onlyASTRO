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


def normalize_pincode_place(place):
    """Remove postal-office metadata from a PIN suggestion before geocoding."""
    if not isinstance(place, str):
        raise ValueError("Select a valid birthplace locality.")
    parts = [part.strip() for part in place.split(",") if part.strip()]
    if not parts:
        raise ValueError("Select a valid birthplace locality.")
    locality = parts[0].split(" — ", 1)[0].strip()
    locality = re.sub(
        r"\s*\((?:B\.?O\.?|S\.?O\.?|H\.?O\.?|BO|SO|HO|Branch Office|Sub Office|Head Office)\)\s*$",
        "", locality, flags=re.IGNORECASE,
    ).strip()
    parts[0] = locality
    query = ", ".join(parts)
    if not locality or len(query) > MAX_PLACE_LENGTH:
        raise ValueError("Selected PIN locality is not a valid birthplace name.")
    return query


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


def _bundled_pincode_lookup(pin):
    """Read postal-office candidates from the bundled India Post snapshot."""
    database = Path(__file__).resolve().parent.parent / "assets" / "db" / "india_pincodes.db"
    if not database.is_file():
        return None
    try:
        with sqlite3.connect(f"file:{database}?mode=ro", uri=True, timeout=2) as db:
            rows = db.execute(
                """SELECT office_name, office_type, delivery_status, district, state_name
                   FROM post_offices WHERE pincode = ?
                   ORDER BY state_name, district, office_name""",
                (pin,),
            ).fetchall()
    except sqlite3.Error:
        return None
    candidates = []
    for office, office_type, delivery_status, district, state in rows:
        office_label = str(office).strip()
        if office_type:
            office_label += " (" + str(office_type).strip() + ")"
        if delivery_status:
            office_label += " — " + str(delivery_status).strip()
        parts = [str(value).strip() for value in (office_label, district, state, "India") if value]
        label = ", ".join(parts)
        if label not in candidates:
            candidates.append(label)
    return candidates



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


def list_indian_pincode_codes(state, district):
    """Return six-digit PIN codes for the selected State and District."""
    if not isinstance(state, str) or not state.strip() or not isinstance(district, str) or not district.strip():
        return []
    database = Path(__file__).resolve().parent.parent / "assets" / "db" / "india_pincodes.db"
    if not database.is_file():
        return []
    with sqlite3.connect(f"file:{database}?mode=ro", uri=True, timeout=2) as db:
        return tuple(row[0] for row in db.execute(
            "SELECT DISTINCT pincode FROM post_offices WHERE state_name = ? AND district = ? ORDER BY pincode",
            (state.strip(), district.strip()),
        ))


def lookup_indian_pincode(pin, timeout=10):
    """Return all matching postal offices from the bundled India directory.

    The bundled directory is a postal-place index only. It is never used as
    an offline coordinate source; the selected named place still passes
    through the existing online birthplace geocoder.
    """
    if not isinstance(pin, str) or not re.fullmatch(r"[1-9][0-9]{5}", pin.strip()):
        raise ValueError("Enter a valid six-digit Indian PIN code.")
    pin = pin.strip()
    local = _bundled_pincode_lookup(pin)
    if local:
        return local

    # Online lookup is a fallback for a missing/older bundled directory.
    connection = http.client.HTTPSConnection(
        "api.zippopotam.us", timeout=timeout,
        context=ssl.create_default_context()
    )
    try:
        connection.request(
            "GET", "/IN/" + pin,
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        )
        response = connection.getresponse()
        if response.status == 404:
            raise ValueError("No Indian postal locality was found for this PIN code.")
        if response.status != 200:
            raise ValueError(f"PIN code service returned HTTP {response.status}.")
        content_type = (response.getheader("Content-Type") or "").split(";", 1)[0].strip().lower()
        if content_type != "application/json":
            raise ValueError("PIN code service returned an unexpected content type.")
        body = response.read(MAX_RESPONSE_BYTES + 1)
        if len(body) > MAX_RESPONSE_BYTES:
            raise ValueError("PIN code service response exceeded the permitted size.")
        result = json.loads(body.decode("utf-8"))
    finally:
        connection.close()

    if not isinstance(result, dict) or not isinstance(result.get("places"), list):
        raise ValueError("PIN code service returned an invalid result.")
    candidates = []
    for row in result["places"]:
        if not isinstance(row, dict):
            continue
        locality = str(row.get("place name") or "").strip()
        state = str(row.get("state") or "").strip()
        if locality and state:
            label = f"{locality}, {state}, India"
            if label not in candidates:
                candidates.append(label)
    if not candidates:
        raise ValueError("No readable locality was returned for this PIN code.")
    return sorted(candidates)
