"""Online birthplace lookup and local-time conversion for JyotiSangam."""
import http.client
import json
import math
import re
import sqlite3
import threading
import time
from pathlib import Path
import ssl
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

NOMINATIM_HOST = "nominatim.openstreetmap.org"
USER_AGENT = "JyotiSangam/0.3 (Android place lookup)"
MAX_PLACE_LENGTH = 200
MAX_RESPONSE_BYTES = 1_000_000


def validate_birthplace_coordinates(latitude, longitude):
    """Validate a paired birthplace coordinate override and return floats."""
    if isinstance(latitude, bool) or isinstance(longitude, bool):
        raise ValueError("Birthplace latitude and longitude must be numeric coordinates, not booleans.")
    try:
        lat, lon = float(latitude), float(longitude)
    except (TypeError, ValueError) as exc:
        raise ValueError("Latitude and longitude must be valid numbers.") from exc
    if not (math.isfinite(lat) and math.isfinite(lon)):
        raise ValueError("Birthplace coordinates must be finite numbers.")
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("Latitude must be -90 to 90 and longitude -180 to 180.")
    return lat, lon
_TIMEZONE_FINDER = None
_TIMEZONE_FINDER_LOCK = threading.Lock()
_NOMINATIM_REQUEST_LOCK = threading.Lock()
_NOMINATIM_LAST_REQUEST = 0.0


def _respect_nominatim_rate_limit():
    """Serialize forward geocoder requests to at most one per second."""
    global _NOMINATIM_LAST_REQUEST
    with _NOMINATIM_REQUEST_LOCK:
        wait = 1.0 - (time.monotonic() - _NOMINATIM_LAST_REQUEST)
        if wait > 0:
            time.sleep(wait)
        _NOMINATIM_LAST_REQUEST = time.monotonic()


def _online_lookup(place, timeout=8):
    """Query a fixed HTTPS endpoint and validate the bounded JSON response."""
    params = urlencode({"q": place, "format": "jsonv2", "limit": 1})
    _respect_nominatim_rate_limit()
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
    if not (math.isfinite(lat) and math.isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("Place service returned coordinates outside valid ranges.")
    return lat, lon, str(row.get("display_name") or place)[:300]



def _birthplace_database():
    """Return the bundled Census town/village database path."""
    return Path(__file__).resolve().parent.parent / "assets" / "db" / "india_birthplaces.db"


def list_indian_birthplaces(query="", limit=100):
    """Return a bounded, alphabetically sorted flat list of Census towns/villages."""
    if not isinstance(query, str):
        return ()
    query = " ".join(query.strip().split())[:100]
    try:
        limit = max(1, min(100, int(limit)))
    except (TypeError, ValueError):
        limit = 100
    database = _birthplace_database()
    if not database.is_file():
        return ()
    with sqlite3.connect(f"file:{database}?mode=ro", uri=True, timeout=2) as db:
        if query:
            rows = db.execute(
                """SELECT DISTINCT place_name, place_type, district_name, state_name
                   FROM settlements
                   WHERE place_name LIKE ? COLLATE NOCASE
                   ORDER BY place_name COLLATE NOCASE, district_name, state_name
                   LIMIT ?""",
                (query + "%", limit),
            ).fetchall()
        else:
            rows = db.execute(
                """SELECT DISTINCT place_name, place_type, district_name, state_name
                   FROM settlements
                   ORDER BY place_name COLLATE NOCASE, district_name, state_name
                   LIMIT ?""",
                (limit,),
            ).fetchall()
    return tuple(
        f"{name} ({kind}), {district}, {state}, India"
        for name, kind, district, state in rows
    )


def search_birthplaces_online(query, timeout=8, limit=8):
    """Search worldwide birthplaces after an explicit user action.

    This is deliberately a button-triggered search, not per-keystroke
    autocomplete, to respect the public Nominatim service usage policy.
    The caller must let the user choose one result before using coordinates.
    """
    if not isinstance(query, str):
        raise ValueError("Enter a place name to search.")
    if any(ord(char) < 32 for char in query):
        raise ValueError("Place names must not contain control characters.")
    query = " ".join(query.strip().split())
    if len(query) < 3:
        raise ValueError("Type at least 3 characters to search for a birthplace.")
    if len(query) > MAX_PLACE_LENGTH or any(ord(char) < 32 for char in query):
        raise ValueError("Place names must be 200 characters or fewer and contain no control characters.")
    if re.fullmatch(r"\s*-?\d+(?:\.\d+)?\s*[,; ]\s*-?\d+(?:\.\d+)?\s*", query):
        raise ValueError("Search by a place name, not a coordinate pair.")
    limit = max(1, min(8, int(limit)))
    params = urlencode({
        "q": query, "format": "jsonv2", "limit": limit,
        "addressdetails": 1, "accept-language": "en",
    })
    _respect_nominatim_rate_limit()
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
    if not isinstance(rows, list):
        raise ValueError("Place service returned an invalid result list.")
    candidates = []
    for row in rows[:limit]:
        if not isinstance(row, dict):
            continue
        try:
            lat, lon = float(row["lat"]), float(row["lon"])
        except (KeyError, TypeError, ValueError):
            continue
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            continue
        label = str(row.get("display_name") or "").strip()[:300]
        if not label:
            continue
        candidates.append({
            "display_name": label,
            "lat": lat,
            "lon": lon,
            "category": str(row.get("category") or row.get("class") or "")[:80],
            "type": str(row.get("type") or "")[:80],
        })
    if not candidates:
        raise ValueError("No matching places were found. Try adding the district, state or country.")
    return tuple(candidates)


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


def _online_timezone_lookup(lat, lon, timeout=8):
    """Resolve an IANA timezone for coordinates using Open-Meteo's timezone field."""
    params = urlencode({
        "latitude": f"{float(lat):.6f}",
        "longitude": f"{float(lon):.6f}",
        "current": "temperature_2m",
        "timezone": "auto",
    })
    connection = http.client.HTTPSConnection(
        "api.open-meteo.com", timeout=timeout,
        context=ssl.create_default_context()
    )
    try:
        connection.request(
            "GET", "/v1/forecast?" + params,
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        )
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f"Timezone service returned HTTP {response.status}.")
        content_type = (response.getheader("Content-Type") or "").split(";", 1)[0].strip().lower()
        if content_type != "application/json":
            raise ValueError("Timezone service returned an unexpected content type.")
        body = response.read(64_001)
        if len(body) > 64_000:
            raise ValueError("Timezone service response exceeded the permitted size.")
        payload = json.loads(body.decode("utf-8"))
    finally:
        connection.close()
    zone = payload.get("timezone") if isinstance(payload, dict) else None
    if not isinstance(zone, str) or not zone or zone == "GMT":
        raise ValueError("Timezone service did not return a usable IANA timezone.")
    return zone


def resolve_timezone_id(lat, lon, timezone_id=None):
    """Resolve coordinates to an IANA timezone; never guess from longitude."""
    if isinstance(lat, bool) or isinstance(lon, bool):
        raise ValueError("Birthplace latitude and longitude must be numeric coordinates, not booleans.")
    try:
        lat, lon = float(lat), float(lon)
    except (TypeError, ValueError) as exc:
        raise ValueError("Valid birthplace latitude and longitude are required.") from exc
    if not (math.isfinite(lat) and math.isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("Birthplace coordinates are outside valid ranges.")
    if timezone_id:
        zone = str(timezone_id).strip()
        if not zone or len(zone) > 100 or any(ch.isspace() for ch in zone):
            raise ValueError("Enter a valid IANA timezone identifier.")
        try:
            from zoneinfo import ZoneInfo
            ZoneInfo(zone)
        except Exception as exc:
            raise ValueError(
                "The selected timezone is not available in the installed IANA timezone database."
            ) from exc
        return zone
    # Prefer an installed offline polygon database; otherwise resolve the
    # timezone online as part of the user's explicit birthplace verification.
    # Never estimate a timezone from longitude.
    try:
        from timezonefinder import TimezoneFinder
        global _TIMEZONE_FINDER
        with _TIMEZONE_FINDER_LOCK:
            if _TIMEZONE_FINDER is None:
                _TIMEZONE_FINDER = TimezoneFinder()
            finder = _TIMEZONE_FINDER
        zone = finder.timezone_at(lat=lat, lng=lon)
        if zone:
            return zone
    except ImportError:
        pass
    except Exception:
        # An offline-data failure must not prevent the documented online
        # fallback. The caller still receives an actionable error if both fail.
        pass
    try:
        return _online_timezone_lookup(lat, lon)
    except Exception as exc:
        raise ValueError(
            "Could not determine the IANA timezone for this birthplace. "
            "Check the internet connection or choose the timezone manually. "
            f"Details: {str(exc)[:100]}"
        ) from exc


def local_to_utc(date_text, time_text, lat, lon, place,
                 utc_offset_hours=None, timezone_id=None, fold=None):
    """Convert a historical local birth time using an IANA timezone.

    A caller-supplied IANA timezone may be used when the offline polygon
    database is unavailable. Fixed offsets are retained only as an explicit,
    user-supplied override for compatibility; they are never inferred here.
    Ambiguous/nonexistent DST wall times are rejected rather than guessed.
    """
    if not isinstance(date_text, str) or not isinstance(time_text, str):
        raise ValueError("Birth date and local time must be text.")
    if fold is not None and (isinstance(fold, bool) or fold not in (0, 1)):
        raise ValueError("DST fold must be 0, 1 or None.")
    try:
        local = datetime.strptime(
            date_text + " " + time_text, "%Y-%m-%d %H:%M:%S"
        )
    except ValueError:
        try:
            local = datetime.strptime(
                date_text + " " + time_text, "%Y-%m-%d %H:%M"
            )
        except ValueError as exc:
            raise ValueError("Enter a valid birth date and local time.") from exc

    if utc_offset_hours is not None:
        if isinstance(utc_offset_hours, bool):
            raise ValueError("The manually supplied UTC offset is invalid.")
        try:
            offset = float(utc_offset_hours)
        except (TypeError, ValueError) as exc:
            raise ValueError("The manually supplied UTC offset is invalid.") from exc
        if not -14 <= offset <= 14:
            raise ValueError("UTC offset must be between -14 and +14 hours.")
        return (local - timedelta(hours=offset)).replace(tzinfo=timezone.utc)

    zone_name = resolve_timezone_id(lat, lon, timezone_id=timezone_id)
    try:
        from zoneinfo import ZoneInfo
        zone = ZoneInfo(zone_name)
    except Exception as exc:
        raise ValueError(
            "IANA timezone data is unavailable. Install the tzdata database or select a supported timezone."
        ) from exc

    candidates = []
    for candidate_fold in (0, 1):
        aware = local.replace(tzinfo=zone, fold=candidate_fold)
        utc_candidate = aware.astimezone(timezone.utc)
        round_trip = utc_candidate.astimezone(zone).replace(tzinfo=None)
        if round_trip == local:
            candidates.append((candidate_fold, aware, utc_candidate))

    # During a DST spring-forward gap no fold round-trips to the wall time.
    if not candidates:
        raise ValueError(
            f"{local:%Y-%m-%d %H:%M} does not exist in {zone_name} because of a clock change. "
            "Please verify the recorded birth time."
        )

    distinct = {item[2] for item in candidates}
    if len(distinct) > 1:
        if fold not in (0, 1):
            raise ValueError(
                f"{local:%Y-%m-%d %H:%M} occurs twice in {zone_name} because of a clock change. "
                "The earlier or later occurrence must be confirmed."
            )
        for candidate_fold, _aware, utc_candidate in candidates:
            if candidate_fold == fold:
                return utc_candidate
        raise ValueError("The selected DST occurrence is not valid for this birth time.")

    return candidates[0][2]


def resolve_birthplace(place, selected=None):
    """Resolve the exact user-selected online result or one unambiguous search match.

    A cached candidate is accepted only when its displayed label still exactly
    matches the editable field. This prevents stale coordinates being reused
    after the user changes the birthplace text.
    """
    if not isinstance(place, str) or not place.strip():
        raise ValueError("Enter a named birthplace before selecting coordinates.")
    place = " ".join(place.strip().split())
    if len(place) > MAX_PLACE_LENGTH or any(ord(char) < 32 for char in place):
        raise ValueError("Place names must be 200 characters or fewer and contain no control characters.")
    if isinstance(selected, dict) and selected.get("display_name") == place:
        if isinstance(selected.get("lat"), bool) or isinstance(selected.get("lon"), bool):
            raise ValueError("The selected birthplace coordinates must be numeric, not booleans.")
        try:
            lat, lon = float(selected["lat"]), float(selected["lon"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("The selected birthplace has invalid coordinates. Search and select it again.") from exc
        if not (math.isfinite(lat) and math.isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError("The selected birthplace coordinates are outside valid ranges.")
        return lat, lon, str(selected["display_name"])[:300]
    candidates = search_birthplaces_online(place, limit=8)
    if len(candidates) > 1:
        raise ValueError(
            "More than one place matches this name. Open Find and Select Birthplace Online "
            "and choose the exact city, town or village before generating the chart."
        )
    candidate = candidates[0]
    return candidate["lat"], candidate["lon"], candidate["display_name"]
