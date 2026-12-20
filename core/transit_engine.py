"""Date-stamped sidereal transit positions and Parashari sign aspects."""
from datetime import date, datetime, time, timezone
from math import isfinite

from core.astro_engine import ayanamsa, julian_day, norm, planetary_longitudes, sign

SPECIAL_ASPECTS = {"Mars": (4, 7, 8), "Jupiter": (5, 7, 9), "Saturn": (3, 7, 10)}


def _utc_datetime(value):
    if isinstance(value, date) and not isinstance(value, datetime):
        value = datetime.combine(value, time(12), tzinfo=timezone.utc)
    if not isinstance(value, datetime):
        raise TypeError("Transit date must be a date or datetime.")
    if value.tzinfo is None:
        raise ValueError("Transit datetime must include a timezone.")
    return value.astimezone(timezone.utc)


def _finite_number(value, name):
    """Convert a real numeric setting to float, rejecting booleans and infinities."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a real numeric value.")
    result = float(value)
    if not isfinite(result):
        raise ValueError(f"{name} must be finite.")
    return result


def _selected_planets(planets):
    """Validate and de-duplicate a supported iterable of planet names."""
    if isinstance(planets, (str, bytes)):
        raise TypeError("Transit planets must be an iterable of planet names, not a string.")
    try:
        selected = tuple(planets)
    except TypeError as exc:
        raise TypeError("Transit planets must be an iterable of planet names.") from exc
    if any(not isinstance(planet, str) for planet in selected):
        raise TypeError("Every transit planet name must be a string.")
    selected = tuple(dict.fromkeys(selected))
    supported = {"Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Rahu", "Ketu"}
    unknown = set(selected) - supported
    if not selected or unknown:
        raise ValueError("Unsupported or empty transit planet selection: " + ", ".join(sorted(unknown)))
    return selected


def calculate_transit_snapshot(moment, natal_ascendant_sidereal):
    """Calculate tropical ephemeris positions, convert to Lahiri mean sidereal,
    then derive whole-sign houses from the natal sidereal ascendant.
    """
    moment = _utc_datetime(moment)
    jd = julian_day(moment)
    ay = ayanamsa(jd)
    tropical = planetary_longitudes(jd)
    sidereal = {planet: norm(value - ay) for planet, value in tropical.items()}
    ascendant = _finite_number(natal_ascendant_sidereal, "Natal sidereal ascendant")
    asc_sign = int(norm(ascendant) // 30)
    houses = {
        planet: (int(longitude // 30) - asc_sign) % 12 + 1
        for planet, longitude in sidereal.items()
    }
    aspects = []
    for planet, longitude in sidereal.items():
        if planet in ("Rahu", "Ketu"):
            continue  # Node aspects vary by lineage; do not silently choose one.
        source_sign = int(longitude // 30)
        offsets = SPECIAL_ASPECTS.get(planet, (7,))
        for offset in offsets:
            target_sign = (source_sign + offset - 1) % 12
            aspects.append({
                "planet": planet,
                "target_sign": sign(target_sign * 30.0),
                "target_house": (target_sign - asc_sign) % 12 + 1,
                "traditional_offset": offset,
            })
    return {
        "date_utc": moment.isoformat(),
        "julian_day": jd,
        "ayanamsa_degrees": ay,
        "ayanamsa_model": "Lahiri IENA mean polynomial",
        "positions_sidereal": sidereal,
        "whole_sign_houses_from_natal_ascendant": houses,
        "parashari_sign_aspects": aspects,
        "method_note": "Monthly planning snapshots use the 15th at 12:00 UTC; exact ingress dates require interval/root-finding around sign boundaries.",
    }

SIGN_NAMES = (
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
)


def calculate_transit_events(
    start,
    end,
    planets=("Jupiter", "Saturn", "Mars"),
    step_days=1,
    precision_seconds=1,
):
    """Find sidereal sign ingresses by bracketing and bisection.

    The event time is the root of the selected planet's Lahiri-IENA sidereal
    longitude crossing a 30-degree sign boundary. Daily sampling captures
    direct and retrograde crossings for the supported planets; bisection then
    refines the model's crossing time to the requested precision. The reported
    numerical precision is not a claim that the underlying ephemeris is exact
    to one second.
    """
    from datetime import timedelta
    from math import floor

    start = _utc_datetime(start)
    end = _utc_datetime(end)
    if end <= start:
        raise ValueError("Transit event end must be later than start.")
    step_days = _finite_number(step_days, "Transit event sampling interval")
    precision_seconds = _finite_number(precision_seconds, "Transit event precision")
    if not 0.0 < step_days <= 7.0:
        raise ValueError("Transit event sampling interval must be >0 and <=7 days.")
    if precision_seconds <= 0:
        raise ValueError("Transit event precision must be positive.")

    selected = _selected_planets(planets)

    cache = {}

    def positions(moment):
        key = moment.timestamp()
        if key not in cache:
            jd = julian_day(moment)
            tropical = planetary_longitudes(jd)
            ay = ayanamsa(jd)
            cache[key] = {
                planet: norm(tropical[planet] - ay)
                for planet in selected
            }
        return cache[key]

    def signed_delta(value, origin):
        return (value - origin + 180.0) % 360.0 - 180.0

    def refine(left, right, origin, boundary, direction, planet):
        while (right - left).total_seconds() > precision_seconds:
            middle = left + (right - left) / 2
            value = origin + signed_delta(positions(middle)[planet], origin)
            if direction > 0:
                if value >= boundary:
                    right = middle
                else:
                    left = middle
            else:
                if value <= boundary:
                    right = middle
                else:
                    left = middle
        return right

    events = []
    current = start
    current_positions = positions(current)
    while current < end:
        following = min(current + timedelta(days=step_days), end)
        following_positions = positions(following)
        for planet in selected:
            origin = current_positions[planet]
            destination = following_positions[planet]
            movement = signed_delta(destination, origin)
            if abs(movement) < 1e-10:
                continue

            if movement > 0:
                boundary = (floor(origin / 30.0) + 1) * 30.0
                crossed = origin + 1e-9 < boundary <= origin + movement + 1e-9
                direction = 1
            else:
                boundary = floor((origin - 1e-9) / 30.0) * 30.0
                crossed = origin - 1e-9 > boundary >= origin + movement - 1e-9
                direction = -1

            if not crossed:
                continue

            event_time = refine(
                current, following, origin, boundary, direction, planet
            )
            if direction > 0:
                from_index = int(floor((boundary - 1e-7) / 30.0)) % 12
                to_index = int(floor((boundary + 1e-7) / 30.0)) % 12
            else:
                from_index = int(floor((boundary + 1e-7) / 30.0)) % 12
                to_index = int(floor((boundary - 1e-7) / 30.0)) % 12

            events.append({
                "planet": planet,
                "event_type": "sidereal_sign_ingress",
                "direction": "direct" if direction > 0 else "retrograde",
                "from_sign": SIGN_NAMES[from_index],
                "to_sign": SIGN_NAMES[to_index],
                "longitude_sidereal_degrees": boundary % 360.0,
                "moment_utc": event_time.isoformat(),
                "julian_day": julian_day(event_time),
                "ayanamsa_model": "Lahiri IENA mean polynomial",
                "sampling_interval_days": step_days,
                "root_precision_seconds": precision_seconds,
                "precision_note": (
                    "Root-refinement tolerance for this model; not a guarantee "
                    "of equivalent physical ephemeris accuracy."
                ),
            })

        current = following
        current_positions = following_positions

    events.sort(key=lambda item: (item["moment_utc"], item["planet"]))
    return events
