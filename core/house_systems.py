"""Placidus house cusps using temporal semi-arc division.

The solver uses the same UT1-proxy/TT and mean-obliquity conventions as the
core ascendant routine. Placidus is undefined where the required diurnal
semi-arc is not real (circumpolar geometry); those cases fail explicitly.
"""
from math import asin, acos, atan2, cos, sin, tan, radians, degrees, isfinite

from core.astro_engine import ascendant, norm
from core.precision_ephemeris import _validated_julian_day, terrestrial_julian_day


def _obliquity_radians(jd):
    jd_tt = terrestrial_julian_day(jd)
    t = (jd_tt - 2451545.0) / 36525.0
    arcsec = (
        84381.406 - 46.836769 * t - 0.0001831 * t ** 2
        + 0.00200340 * t ** 3 - 5.76e-7 * t ** 4 - 4.34e-8 * t ** 5
    )
    return radians(arcsec / 3600.0)


def _ramc_radians(jd, longitude):
    t = (jd - 2451545.0) / 36525.0
    gmst = (
        280.46061837 + 360.98564736629 * (jd - 2451545.0)
        + 0.000387933 * t * t - (t ** 3) / 38710000.0
    )
    return radians(norm(gmst + longitude))


def _equatorial_coordinates(ecliptic_longitude, epsilon):
    lam = radians(ecliptic_longitude)
    ra = atan2(sin(lam) * cos(epsilon), cos(lam))
    dec = asin(max(-1.0, min(1.0, sin(epsilon) * sin(lam))))
    return ra, dec


def _semi_arcs(ecliptic_longitude, epsilon, latitude):
    _, dec = _equatorial_coordinates(ecliptic_longitude, epsilon)
    argument = -tan(latitude) * __import__("math").tan(dec)
    if not -1.0 <= argument <= 1.0:
        return None
    diurnal = acos(argument)
    return diurnal, __import__("math").pi - diurnal


def _solve_cusp(target_fraction, sector_start, sector_end, target_kind,
                epsilon, latitude, ramc, expected):
    """Find one temporal-house cusp in its relevant 90-degree quadrant."""
    def residual(lam):
        ra, _ = _equatorial_coordinates(lam, epsilon)
        hour_angle = (degrees(ramc - ra)) % 360.0
        arcs = _semi_arcs(lam, epsilon, latitude)
        if arcs is None:
            return None
        diurnal, nocturnal = arcs
        target = (target_fraction * degrees(diurnal)
                  if target_kind == "diurnal"
                  else 360.0 - target_fraction * degrees(nocturnal))
        return (hour_angle - target + 180.0) % 360.0 - 180.0

    samples = 720
    roots = []
    previous_x = sector_start
    previous_y = residual(previous_x)
    for index in range(1, samples + 1):
        x = sector_start + (sector_end - sector_start) * index / samples
        y = residual(x)
        if previous_y is not None and y is not None:
            if abs(previous_y) < 1e-8:
                roots.append(previous_x)
            elif previous_y * y < 0.0:
                lo, hi = previous_x, x
                flo = previous_y
                for _ in range(60):
                    mid = (lo + hi) / 2.0
                    fm = residual(mid)
                    if fm is None:
                        break
                    if abs(fm) < 1e-10:
                        lo = hi = mid
                        break
                    if flo * fm <= 0.0:
                        hi = mid
                    else:
                        lo, flo = mid, fm
                candidate = (lo + hi) / 2.0
                check = residual(candidate)
                if check is not None and abs(check) < 1e-6:
                    roots.append(candidate)
        previous_x, previous_y = x, y
    if not roots:
        raise ValueError(
            "Placidus cusp is undefined for this latitude/date or no stable "
            "root exists in the expected quadrant."
        )
    return norm(min(roots, key=lambda value: abs(value - expected)))


def placidus_house_cusps(jd, latitude, longitude):
    """Return tropical Placidus cusps 1..12 in ecliptic degrees.

    Uses temporal semi-arc trisection. The function rejects non-finite or
    non-numeric coordinates and circumpolar cases rather than substituting
    equal-house or whole-sign cusps.
    """
    jd = _validated_julian_day(jd)
    for value, label in ((latitude, "Latitude"), (longitude, "Longitude")):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(label + " must be numeric.")
        if not isfinite(float(value)):
            raise ValueError(label + " must be finite.")
    latitude = float(latitude)
    longitude = float(longitude)
    if not -90.0 < latitude < 90.0:
        raise ValueError("Latitude must be strictly between -90 and +90 degrees.")
    if not -180.0 <= longitude <= 180.0:
        raise ValueError("Longitude must be between -180 and +180 degrees.")

    epsilon = _obliquity_radians(jd)
    phi = radians(latitude)
    ramc = _ramc_radians(jd, longitude)
    ramc_deg = degrees(ramc)
    mc = norm(degrees(atan2(sin(ramc), cos(ramc) * cos(epsilon))))
    ic = norm(mc + 180.0)
    asc = ascendant(jd, latitude, longitude)

    # House cusps follow one zodiacal cycle in house-number order. With
    # hour angle measured westward from the MC, houses 11/12 lie in the
    # preceding quadrant (MC-90..MC), while houses 9/8 lie in the following
    # quadrant (MC..MC+90). The target fractions must use the same direction
    # as the selected quadrant; otherwise opposite-side roots create a
    # multi-wrap cusp sequence even at ordinary mid-latitudes.
    cusp11 = _solve_cusp(1.0 / 3.0, mc - 90.0, mc, "diurnal",
                         epsilon, phi, ramc, mc - 30.0)
    cusp12 = _solve_cusp(2.0 / 3.0, mc - 90.0, mc, "diurnal",
                         epsilon, phi, ramc, mc - 60.0)
    cusp9 = _solve_cusp(1.0 / 3.0, mc, mc + 90.0, "nocturnal",
                        epsilon, phi, ramc, mc + 30.0)
    cusp8 = _solve_cusp(2.0 / 3.0, mc, mc + 90.0, "nocturnal",
                        epsilon, phi, ramc, mc + 60.0)

    values = {
        1: asc, 2: norm(cusp8 + 180.0), 3: norm(cusp9 + 180.0),
        4: ic, 5: norm(cusp11 + 180.0), 6: norm(cusp12 + 180.0),
        7: norm(asc + 180.0), 8: cusp8, 9: cusp9, 10: mc,
        11: cusp11, 12: cusp12,
    }
    return values
