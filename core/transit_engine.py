"""Date-stamped sidereal transit positions and Parashari sign aspects."""
from datetime import date, datetime, time, timezone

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


def calculate_transit_snapshot(moment, natal_ascendant_sidereal):
    """Calculate tropical ephemeris positions, convert to Lahiri mean sidereal,
    then derive whole-sign houses from the natal sidereal ascendant.
    """
    moment = _utc_datetime(moment)
    jd = julian_day(moment)
    ay = ayanamsa(jd)
    tropical = planetary_longitudes(jd)
    sidereal = {planet: norm(value - ay) for planet, value in tropical.items()}
    asc_sign = int(norm(float(natal_ascendant_sidereal)) // 30)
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
