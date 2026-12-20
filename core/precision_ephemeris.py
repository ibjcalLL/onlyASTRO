"""Open-source precision ephemeris adapter for JyotiSangam.

Astronomy Engine uses VSOP87/NOVAS-derived algorithms and the Python
implementation has no third-party runtime dependencies. Its documented
accuracy target is approximately one arcminute; it is not a JPL DE kernel.
"""
from datetime import datetime, timedelta, timezone
from math import floor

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


def _time_from_julian_day(jd):
    """Convert the app's UTC Julian Day convention to Astronomy Engine Time."""
    if not isinstance(jd, (int, float)):
        raise TypeError("Julian day must be numeric.")
    if not 1_000_000 <= jd <= 4_000_000:
        raise ValueError("Julian day is outside the supported astronomical range.")
    moment = datetime(2000, 1, 1, 12, tzinfo=timezone.utc) + timedelta(days=jd - 2451545.0)
    return astronomy.Time.Make(
        moment.year, moment.month, moment.day, moment.hour, moment.minute,
        moment.second + moment.microsecond / 1_000_000.0,
    )


def terrestrial_julian_day(jd):
    """Convert UTC/UT1 Julian Day to TT using Astronomy Engine's Delta-T model."""
    if not isinstance(jd, (int, float)):
        raise TypeError("Julian day must be numeric.")
    delta_t_seconds = astronomy.DeltaT_EspenakMeeus(float(jd) - 2451545.0)
    return float(jd) + float(delta_t_seconds) / 86400.0


def mean_lunar_node_longitude(jd):
    """Mean ascending lunar node (Rahu) in ecliptic degrees; Ketu is opposite."""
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
    return {name: value % 360.0 for name, value in positions.items()}
