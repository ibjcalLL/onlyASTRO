"""Validated birth-profile foundation for the separate horoscope-matching workflow.

This module deliberately does not calculate a compatibility score. A later
matching layer must use documented, tested traditional rules rather than
turning incomplete chart data into a fabricated Guna Milan result.
"""
from datetime import date
import math
import re


_DATE_RE = re.compile(r"^\\d{4}-\\d{2}-\\d{2}$")
_TIME_RE = re.compile(r"^(?:[01]\\d|2[0-3]):[0-5]\\d(?::[0-5]\\d)?$")


def validate_birth_profile(profile, role="person"):
    """Return a normalized, validated birth profile or raise ValueError.

    Required fields are ISO birth date, local wall-clock time, named
    birthplace, resolved coordinates, and an IANA timezone identifier.
    Coordinates must come from an explicitly selected birthplace result;
    this function never geocodes, guesses a timezone, or reads device GPS.
    """
    if not isinstance(profile, dict):
        raise ValueError(f"The {role} birth details must be provided as a mapping.")

    raw_date = profile.get("date")
    if not isinstance(raw_date, str) or not _DATE_RE.fullmatch(raw_date.strip()):
        raise ValueError(f"Enter the {role}'s birth date as YYYY-MM-DD.")
    date_value = raw_date.strip()
    try:
        date.fromisoformat(date_value)
    except ValueError as exc:
        raise ValueError(f"The {role}'s birth date is not a valid calendar date.") from exc

    raw_time = profile.get("time")
    if not isinstance(raw_time, str) or not _TIME_RE.fullmatch(raw_time.strip()):
        raise ValueError(f"Enter the {role}'s local birth time as HH:MM or HH:MM:SS.")
    time_value = raw_time.strip()
    if len(time_value) == 5:
        time_value += ":00"

    place = profile.get("place")
    if not isinstance(place, str) or not place.strip():
        raise ValueError(f"Enter the {role}'s birthplace.")
    place = " ".join(place.split())
    if len(place) > 300:
        raise ValueError(f"The {role}'s birthplace label is too long.")

    coordinates = []
    for field, low, high in (("latitude", -90.0, 90.0), ("longitude", -180.0, 180.0)):
        value = profile.get(field)
        if isinstance(value, bool):
            raise ValueError(f"The {role}'s {field} is invalid.")
        try:
            number = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Select a verified birthplace with valid {field} coordinates.") from exc
        if not math.isfinite(number) or not low <= number <= high:
            raise ValueError(f"The {role}'s {field} is outside the valid range.")
        coordinates.append(number)

    timezone_id = profile.get("timezone_id")
    if not isinstance(timezone_id, str) or not timezone_id.strip():
        raise ValueError(f"Resolve the IANA timezone for the {role}'s selected birthplace.")
    timezone_id = timezone_id.strip()
    if len(timezone_id) > 100 or any(ord(ch) < 33 for ch in timezone_id):
        raise ValueError(f"The {role}'s timezone identifier is invalid.")

    name = profile.get("name", "")
    if name is None:
        name = ""
    if not isinstance(name, str):
        raise ValueError(f"The {role}'s name must be text.")
    name = " ".join(name.split())[:100]

    return {
        "name": name,
        "date": date_value,
        "time": time_value,
        "place": place,
        "latitude": coordinates[0],
        "longitude": coordinates[1],
        "timezone_id": timezone_id,
    }


def validate_matching_inputs(bride, groom):
    """Validate bride and groom independently and return a stable pair."""
    return {
        "bride": validate_birth_profile(bride, "bride"),
        "groom": validate_birth_profile(groom, "groom"),
    }


def extract_chart_profile(chart, role="person"):
    """Extract only supported Vedic chart facts from calculate_chart output."""
    if not isinstance(chart, dict):
        raise ValueError(f"The {role}'s calculated chart is missing or invalid.")
    vedic = chart.get("Vedic (Sidereal)")
    if not isinstance(vedic, dict):
        raise ValueError(f"The {role}'s chart has no Vedic sidereal section.")
    required = ("ascendant", "moon_sign", "nakshatra", "pada")
    if any(not vedic.get(key) for key in required):
        raise ValueError(f"The {role}'s chart is missing required Moon or ascendant details.")
    pada = vedic.get("pada")
    if isinstance(pada, bool) or not isinstance(pada, int) or not 1 <= pada <= 4:
        raise ValueError(f"The {role}'s Nakshatra pada is invalid.")
    positions = vedic.get("positions")
    if not isinstance(positions, dict) or "Moon" not in positions:
        raise ValueError(f"The {role}'s chart is missing the sidereal Moon longitude.")
    moon_longitude = positions["Moon"]
    if isinstance(moon_longitude, bool):
        raise ValueError(f"The {role}'s sidereal Moon longitude is invalid.")
    try:
        moon_longitude = float(moon_longitude)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"The {role}'s sidereal Moon longitude is invalid.") from exc
    if not math.isfinite(moon_longitude) or not 0 <= moon_longitude < 360:
        raise ValueError(f"The {role}'s sidereal Moon longitude is outside 0–360 degrees.")

    return {
        "ascendant": str(vedic["ascendant"]),
        "moon_sign": str(vedic["moon_sign"]),
        "nakshatra": str(vedic["nakshatra"]),
        "pada": pada,
        "moon_longitude": moon_longitude,
        "method": "Vedic sidereal chart fields from core.astro_engine.calculate_chart",
    }
