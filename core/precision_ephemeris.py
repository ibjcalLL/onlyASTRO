"""Open-source precision ephemeris adapter for JyotiSangam.

Astronomy Engine uses VSOP87/NOVAS-derived algorithms and the Python
implementation has no third-party runtime dependencies. Its documented
accuracy target is approximately one arcminute; it is not a JPL DE kernel.
"""
from datetime import datetime, timedelta, timezone
from math import isfinite

import astronomy


PLANET_BODIES = {
    "Mercury": astronomy.Body.Mercury,
    "Venus": astronomy.Body.Venus,
    "Mars": astronomy.Body.Mars,
    "Jupiter": astronomy.Body.Jupiter,
    "Saturn": astronomy.Body.Saturn,
    "Uranus": astronomy.Body.Uranus,
    "Neptune": astronomy.Body.Neptune,
    "Pluto": astronomy.Body.Pluto,
}


def _validated_julian_day(jd):
    """Return a finite Julian Day in the supported range or fail explicitly."""
    # bool is a subclass of int in Python, but True/False are never valid dates.
    if isinstance(jd, bool) or not isinstance(jd, (int, float)):
        raise TypeError("Julian day must be a real numeric value, not a boolean.")
    value = float(jd)
    if not isfinite(value):
        raise ValueError("Julian day must be finite.")
    if not 1_000_000.0 <= value <= 4_000_000.0:
        raise ValueError("Julian day is outside the supported astronomical range.")
    return value


def _normalize_longitude(value, body="Planet"):
    """Validate and normalize a computed ecliptic longitude."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(body + " longitude must be numeric.")
    value = float(value)
    if not isfinite(value):
        raise ArithmeticError(body + " longitude calculation returned a non-finite value.")
    return value % 360.0


def _time_from_julian_day(jd):
    """Convert the app's UTC Julian Day convention to Astronomy Engine Time."""
    jd = _validated_julian_day(jd)
    moment = datetime(2000, 1, 1, 12, tzinfo=timezone.utc) + timedelta(days=jd - 2451545.0)
    return astronomy.Time.Make(
        moment.year, moment.month, moment.day, moment.hour, moment.minute,
        moment.second + moment.microsecond / 1_000_000.0,
    )


def delta_t_seconds(utc_jd):
    """Estimate TT−UT1 in seconds for a UTC Julian Day used as a UT1 proxy.

    Astronomy Engine's Espenak–Meeus model accepts days from J2000.0 and
    returns Delta-T in seconds. UTC is used as an approximation to UT1 here;
    this does not model the sub-second DUT1 (UT1−UTC) correction.
    """
    utc_jd = _validated_julian_day(utc_jd)
    value = astronomy.DeltaT_EspenakMeeus(utc_jd - 2451545.0)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ArithmeticError("Delta-T model returned a non-numeric value.")
    value = float(value)
    if not isfinite(value):
        raise ArithmeticError("Delta-T model returned a non-finite value.")
    return value


def utc_to_tt_julian_day(utc_jd):
    """Convert UTC JD to approximate TT JD using ΔT = TT−UT1 and UTC≈UT1."""
    utc_jd = _validated_julian_day(utc_jd)
    return utc_jd + delta_t_seconds(utc_jd) / 86400.0


def tt_to_utc_julian_day(tt_jd, *, iterations=5):
    """Invert the approximate UTC→TT conversion by fixed-point iteration."""
    tt_jd = _validated_julian_day(tt_jd)
    if isinstance(iterations, bool) or not isinstance(iterations, int):
        raise TypeError("iterations must be an integer.")
    if not 1 <= iterations <= 20:
        raise ValueError("iterations must be between 1 and 20.")
    utc_jd = tt_jd
    for _ in range(iterations):
        utc_jd = tt_jd - delta_t_seconds(utc_jd) / 86400.0
    return utc_jd


def terrestrial_julian_day(jd):
    """Backward-compatible alias for the UTC/UT1-proxy to TT conversion."""
    return utc_to_tt_julian_day(jd)


def mean_lunar_node_longitude(jd):
    """Mean ascending lunar node (Rahu) in ecliptic degrees; Ketu is opposite."""
    jd = _validated_julian_day(jd)
    t = (jd - 2451545.0) / 36525.0
    omega = (
        125.04452 - 1934.136261 * t + 0.0020708 * t * t
        + (t * t * t) / 450000.0
    )
    return omega % 360.0


def planetary_longitudes(jd):
    """Return apparent geocentric ecliptic-of-date longitudes in degrees.

    The Sun and Moon use dedicated apparent/geocentric routines. Planet
    vectors are geocentric and transformed to the ecliptic of date. Rahu/Ketu
    are explicitly the mean lunar nodes, not true/osculating nodes.
    """
    time = _time_from_julian_day(jd)
    positions = {
        "Sun": astronomy.SunPosition(time).elon,
        "Moon": astronomy.EclipticGeoMoon(time).lon,
    }
    for name, body in PLANET_BODIES.items():
        vector = astronomy.GeoVector(body, time, True)
        positions[name] = astronomy.Ecliptic(vector).elon

    rahu = mean_lunar_node_longitude(jd)
    positions["Rahu"] = rahu
    positions["Ketu"] = (rahu + 180.0) % 360.0
    return {name: _normalize_longitude(value, name) for name, value in positions.items()}
