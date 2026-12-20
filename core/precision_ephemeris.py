"""Open-source precision ephemeris adapter for JyotiSangam.

Astronomy Engine uses VSOP87/NOVAS-derived algorithms and the Python
implementation has no third-party runtime dependencies. Its documented
accuracy target is approximately one arcminute; it is not a JPL DE kernel.
"""
from datetime import datetime, timedelta, timezone
from math import isfinite, sin, cos, radians, degrees, atan2

import astronomy

from core.astronomy_engine_status import validate_engine_runtime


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


def _validated_latitude(value, body="Planet"):
    """Validate a computed ecliptic latitude in degrees."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(body + " latitude must be numeric.")
    value = float(value)
    if not isfinite(value) or not -90.0 <= value <= 90.0:
        raise ArithmeticError(body + " latitude calculation returned an invalid value.")
    return value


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


def _validated_dut1_seconds(dut1_seconds):
    """Validate an explicitly supplied UT1−UTC correction in seconds."""
    if isinstance(dut1_seconds, bool) or not isinstance(dut1_seconds, (int, float)):
        raise TypeError("dut1_seconds must be a numeric value.")
    value = float(dut1_seconds)
    if not isfinite(value):
        raise ValueError("dut1_seconds must be finite.")
    if not -2.0 <= value <= 2.0:
        raise ValueError("dut1_seconds must be within the physical DUT1 range [-2, 2].")
    return value


def utc_to_ut1_julian_day(utc_jd, *, dut1_seconds=0.0):
    """Convert UTC JD to UT1 JD using an explicit UT1−UTC correction.

    The default zero correction preserves the legacy UTC≈UT1 approximation.
    Precision callers should supply DUT1 from a versioned authoritative source.
    """
    utc_jd = _validated_julian_day(utc_jd)
    dut1_seconds = _validated_dut1_seconds(dut1_seconds)
    return utc_jd + dut1_seconds / 86400.0


def utc_to_tt_julian_day(utc_jd, *, dut1_seconds=0.0):
    """Convert UTC JD to TT JD using TT−UT1 Delta-T and explicit DUT1.

    TT = UTC + (UT1−UTC) + (TT−UT1). A zero DUT1 retains the historical
    UTC≈UT1 approximation; this function does not retrieve DUT1 itself.
    """
    ut1_jd = utc_to_ut1_julian_day(utc_jd, dut1_seconds=dut1_seconds)
    return ut1_jd + delta_t_seconds(ut1_jd) / 86400.0


def tt_to_utc_julian_day(tt_jd, *, iterations=5, dut1_seconds=0.0):
    """Invert the DUT1-aware UTC→TT conversion by fixed-point iteration."""
    tt_jd = _validated_julian_day(tt_jd)
    dut1_seconds = _validated_dut1_seconds(dut1_seconds)
    if isinstance(iterations, bool) or not isinstance(iterations, int):
        raise TypeError("iterations must be an integer.")
    if not 1 <= iterations <= 20:
        raise ValueError("iterations must be between 1 and 20.")
    ut1_jd = tt_jd
    for _ in range(iterations):
        ut1_jd = tt_jd - delta_t_seconds(ut1_jd) / 86400.0
    return ut1_jd - dut1_seconds / 86400.0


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


def _moon_ecliptic_cartesian(jd):
    """Return the geocentric Moon vector in ecliptic-of-date Cartesian units."""
    spherical = astronomy.EclipticGeoMoon(_time_from_julian_day(jd))
    lon = radians(spherical.lon)
    lat = radians(spherical.lat)
    distance = float(spherical.dist)
    return (
        distance * cos(lat) * cos(lon),
        distance * cos(lat) * sin(lon),
        distance * sin(lat),
    )


def true_lunar_node_longitude(jd):
    """Estimate the true/osculating ascending node from the Moon's orbital plane.

    The instantaneous orbital normal is r × v. A centred finite difference of
    Astronomy Engine's geocentric ecliptic-of-date lunar vectors estimates v;
    the ascending-node direction is atan2(h_x, -h_y). This is a numerical
    osculating-node estimate, not a JPL-kernel or Swiss-Ephemeris equivalent.
    """
    jd = _validated_julian_day(jd)
    step_days = 0.01
    before = _moon_ecliptic_cartesian(jd - step_days)
    after = _moon_ecliptic_cartesian(jd + step_days)
    velocity = tuple((b - a) / (2.0 * step_days) for a, b in zip(before, after))
    rx, ry, rz = _moon_ecliptic_cartesian(jd)
    vx, vy, vz = velocity
    hx = ry * vz - rz * vy
    hy = rz * vx - rx * vz
    if not isfinite(hx) or not isfinite(hy) or (abs(hx) + abs(hy)) < 1e-15:
        raise ArithmeticError("Could not determine the instantaneous lunar orbital plane.")
    return degrees(atan2(hx, -hy)) % 360.0


def planetary_ecliptic_coordinates(jd, *, node_mode="mean"):
    """Return apparent geocentric ecliptic-of-date longitude and latitude.

    The result maps each supported body to a mapping with longitude_deg and
    latitude_deg. Rahu/Ketu are mathematical node directions and are assigned
    zero ecliptic latitude by definition; their validation remains limited.
    """
    validate_engine_runtime()
    jd = _validated_julian_day(jd)
    if node_mode not in ("mean", "true"):
        raise ValueError("node_mode must be either 'mean' or 'true'.")
    time = _time_from_julian_day(jd)
    sun = astronomy.SunPosition(time)
    moon = astronomy.EclipticGeoMoon(time)
    positions = {
        "Sun": {"longitude_deg": sun.elon, "latitude_deg": sun.elat},
        "Moon": {"longitude_deg": moon.lon, "latitude_deg": moon.lat},
    }
    for name, body in PLANET_BODIES.items():
        vector = astronomy.GeoVector(body, time, True)
        ecliptic = astronomy.Ecliptic(vector)
        positions[name] = {
            "longitude_deg": ecliptic.elon,
            "latitude_deg": ecliptic.elat,
        }

    rahu = (mean_lunar_node_longitude(jd) if node_mode == "mean"
            else true_lunar_node_longitude(jd))
    positions["Rahu"] = {"longitude_deg": rahu, "latitude_deg": 0.0}
    positions["Ketu"] = {"longitude_deg": (rahu + 180.0) % 360.0, "latitude_deg": 0.0}
    return {
        name: {
            "longitude_deg": _normalize_longitude(value["longitude_deg"], name),
            "latitude_deg": _validated_latitude(value["latitude_deg"], name),
        }
        for name, value in positions.items()
    }


def planetary_longitudes(jd, *, node_mode="mean"):
    """Backward-compatible longitude-only API, retaining the existing result shape."""
    coordinates = planetary_ecliptic_coordinates(jd, node_mode=node_mode)
    return {name: value["longitude_deg"] for name, value in coordinates.items()}
