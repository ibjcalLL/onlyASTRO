"""KP-style star/sub/sub-sub lord calculations.

This module uses the app's approximate sidereal longitudes and equal-house cusps.
It exposes the full 120-year Vimshottari proportional subdivision sequence, but
labels the result as KP-inspired until a precision ephemeris and Placidus cusp
engine are integrated. It must not be presented as certified KP software.
"""
from core.astro_engine import DASHAS, YEARS, norm, sign

NAKSHATRAS = (
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni",
    "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha",
    "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha",
    "Shravana", "Dhanishta", "Shatabhisha", "Purva Bhadrapada",
    "Uttara Bhadrapada", "Revati",
)
NAK_SPAN = 360.0 / 27.0
DASHA_TOTAL = float(sum(YEARS))

SIGN_RULERS = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury",
    "Cancer": "Moon", "Leo": "Sun", "Virgo": "Mercury",
    "Libra": "Venus", "Scorpio": "Mars", "Sagittarius": "Jupiter",
    "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter",
}
WEEKDAY_LORDS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")


def calculate_ruling_planets(julian_day, ascendant_longitude, moon_longitude):
    """Return the conventional five KP ruling-planet roles for a supplied moment.

    The roles are weekday lord, ascendant sign lord, ascendant star lord,
    Moon sign lord and Moon star lord. This is a transparent convention-based
    list; it does not claim that every KP lineage uses identical tie-breaks.
    """
    values = (julian_day, ascendant_longitude, moon_longitude)
    if any(isinstance(value, bool) for value in values):
        raise ValueError("Julian day and both longitudes must be finite numbers.")
    try:
        jd, asc, moon = (float(value) for value in values)
    except (TypeError, ValueError):
        raise ValueError("Julian day and both longitudes must be finite numbers.")
    import math
    if not all(math.isfinite(value) for value in (jd, asc, moon)):
        raise ValueError("Julian day and both longitudes must be finite numbers.")

    # JD 2451545.0 is Saturday; this maps the civil weekday at the JD's
    # represented instant using the standard Julian-day weekday relation.
    weekday_index = int(math.floor(jd + 1.5)) % 7
    weekday_lord = WEEKDAY_LORDS[weekday_index]
    asc_details = _division_lords(asc, depth=1)
    moon_details = _division_lords(moon, depth=1)
    roles = {
        "weekday_lord": weekday_lord,
        "ascendant_sign_lord": SIGN_RULERS[sign(asc)],
        "ascendant_star_lord": asc_details["nakshatra_lord"],
        "moon_sign_lord": SIGN_RULERS[sign(moon)],
        "moon_star_lord": moon_details["nakshatra_lord"],
    }
    unique = list(dict.fromkeys(roles.values()))
    return {
        "roles": roles,
        "unique_planets": unique,
        "method": "Five-role KP ruling-planet convention: weekday, Ascendant sign/star, Moon sign/star.",
        "limitations": [
            "The result depends on the supplied Julian day and sidereal longitudes.",
            "Some KP traditions apply additional tie-breaks or different query-time conventions.",
            "This remains KP-inspired while the chart uses approximate longitudes and equal-house cusps.",
        ],
    }


def _division_lords(longitude, depth=3):
    """Return nakshatra lord and recursively nested Vimshottari sub-lords."""
    if isinstance(longitude, bool) or not isinstance(longitude, (int, float)):
        raise TypeError("KP longitude must be numeric.")
    import math
    if not math.isfinite(float(longitude)):
        raise ValueError("KP longitude must be finite.")
    if isinstance(depth, bool) or not isinstance(depth, int) or depth not in (1, 2, 3):
        raise ValueError("KP subdivision depth must be 1, 2 or 3.")
    lon = norm(float(longitude))
    nak_index = min(26, int(lon / NAK_SPAN))
    within = lon - nak_index * NAK_SPAN
    sequence_start = nak_index % 9
    sequence = [DASHAS[(sequence_start + i) % 9] for i in range(9)]
    cursor = 0.0
    selected = sequence[-1]
    fraction = within / NAK_SPAN
    for lord in sequence:
        width = YEARS[DASHAS.index(lord)] / DASHA_TOTAL
        if fraction < cursor + width or lord == sequence[-1]:
            selected = lord
            fraction = (fraction - cursor) / width if width else 0.0
            break
        cursor += width
    result = {
        "nakshatra": NAKSHATRAS[nak_index],
        "nakshatra_lord": DASHAS[sequence_start],
        "sub_lord": selected,
    }
    if depth >= 3:
        sub_sequence_start = DASHAS.index(selected)
        sub_sequence = [DASHAS[(sub_sequence_start + i) % 9] for i in range(9)]
        cursor = 0.0
        selected_sub = sub_sequence[-1]
        for lord in sub_sequence:
            width = YEARS[DASHAS.index(lord)] / DASHA_TOTAL
            if fraction < cursor + width or lord == sub_sequence[-1]:
                selected_sub = lord
                break
            cursor += width
        result["sub_sub_lord"] = selected_sub
    return result


def _house_from_cusps(longitude, cusps):
    """Return the 1-based house containing a sidereal longitude."""
    lon = norm(longitude)
    ordered = [norm(cusps[index]) for index in range(1, 13)]
    for index, cusp in enumerate(ordered):
        following = ordered[(index + 1) % 12]
        span = (following - cusp) % 360.0
        offset = (lon - cusp) % 360.0
        if span > 0.0 and offset < span:
            return index + 1
    # Exact cusp boundary belongs to the house beginning at that cusp.
    distances = [(norm(lon - cusp), index + 1) for index, cusp in enumerate(ordered)]
    return min(distances)[1]


def calculate_kp_layer(positions, ascendant_longitude, julian_day=None, *,
                       house_system="equal", latitude=None, longitude=None,
                       ayanamsa_degrees=None):
    """Calculate KP star/sub lords with an explicit equal or Placidus cusp system.

    Equal-house behavior remains the backward-compatible default. Placidus
    requires the birth JD, geographic coordinates and tropical-to-sidereal
    ayanamsha so that tropical cusps are converted to the chart's sidereal frame.
    """
    planets = dict(positions)
    # Mean lunar node; Ketu is exactly opposite Rahu in this simplified layer.
    # The node is intentionally marked mean-node/approximate.
    rahu = norm(125.04452 - 0.0529538083 * ((julian_day or 2451545.0) - 2451545.0))
    planets.setdefault("Rahu", rahu)
    planets.setdefault("Ketu", norm(rahu + 180.0))
    planetary = {}
    for name, planet_longitude in planets.items():
        details = _division_lords(planet_longitude)
        details.update({"longitude": round(norm(planet_longitude), 6), "sign": sign(planet_longitude)})
        planetary[name] = details

    if house_system not in ("equal", "placidus"):
        raise ValueError("house_system must be 'equal' or 'placidus'.")
    if house_system == "placidus":
        if julian_day is None or latitude is None or longitude is None or ayanamsa_degrees is None:
            raise ValueError(
                "Placidus KP cusps require julian_day, latitude, longitude and ayanamsa_degrees."
            )
        from core.house_systems import placidus_house_cusps
        tropical_cusps = placidus_house_cusps(julian_day, latitude, longitude)
        cusp_positions = {
            house: norm(value - float(ayanamsa_degrees))
            for house, value in tropical_cusps.items()
        }
    else:
        cusp_positions = {
            house: norm(ascendant_longitude + (house - 1) * 30.0)
            for house in range(1, 13)
        }

    cusps = []
    for house in range(1, 13):
        cusp_lon = cusp_positions[house]
        details = _division_lords(cusp_lon)
        details.update({"house": house, "longitude": round(cusp_lon, 6), "sign": sign(cusp_lon)})
        cusps.append(details)

    # KP-style planet significators: occupancy first, then ownership.
    # In Placidus mode occupancy is determined by the actual adjacent cusp arcs.
    significators = {}
    for planet, longitude in planets.items():
        occupied = (
            _house_from_cusps(longitude, cusp_positions)
            if house_system == "placidus"
            else min(12, int(norm(longitude - ascendant_longitude) // 30) + 1)
        )
        owned = [c["house"] for c in cusps if SIGN_RULERS[c["sign"]] == planet]
        significators[planet] = {
            "occupied_house": occupied,
            "owned_houses": owned,
            "star_lord": planetary[planet]["nakshatra_lord"],
            "sub_lord": planetary[planet]["sub_lord"],
        }
    from core.kp_significators import build_significator_evidence
    evidence = build_significator_evidence(planetary, significators, cusps)
    return {
        "planetary_lords": planetary,
        "cusp_lords": cusps,
        "significators": significators,
        "significator_evidence": evidence,
        "ruling_planets": calculate_ruling_planets(2451545.0 if julian_day is None else julian_day, ascendant_longitude, planets.get("Moon")),
        "house_system": house_system,
        "method": (
            "KP-inspired Vimshottari star/sub/sub-sub divisions; "
            + ("Placidus cusps converted from tropical to sidereal." if house_system == "placidus"
               else "equal-house cusps.")
        ),
        "limitations": (
            "Approximate planetary longitudes and mean node remain. Placidus mode "
            "integrates the app's temporal semi-arc cusp solver but still requires "
            "independent external cusp fixtures and boundary validation."
        ),
    }


def time_sensitivity(chart_builder, birth_utc, latitude, longitude):
    """Compare adjacent seconds to flag a KP boundary crossing, not predict events."""
    from datetime import timedelta
    base = chart_builder(birth_utc, latitude, longitude)
    before = chart_builder(birth_utc - timedelta(seconds=1), latitude, longitude)
    after = chart_builder(birth_utc + timedelta(seconds=1), latitude, longitude)
    def signature(chart):
        kp = chart.get("systems", {}).get("KP-inspired", {})
        return tuple(
            (p, v.get("sub_lord"), v.get("sub_sub_lord"))
            for p, v in sorted(kp.get("planetary_lords", {}).items())
        ) + tuple(
            (f"cusp{c['house']}", c.get("sub_lord"), c.get("sub_sub_lord"))
            for c in kp.get("cusp_lords", [])
        )
    base_sig = signature(base)
    return {
        "checked_seconds": [-1, 0, 1],
        "boundary_sensitive": signature(before) != base_sig or signature(after) != base_sig,
        "note": "A one-second shift changes a KP subdivision." if (
            signature(before) != base_sig or signature(after) != base_sig
        ) else "No KP subdivision boundary crossing detected within ±1 second.",
    }

def compare_second_boundaries(positions, ascendant_longitude, julian_day, latitude, longitude):
    """Compare KP lord assignments at birth time and adjacent one-second offsets."""
    from core.astro_engine import planetary_longitudes, ayanamsa, ascendant as calc_ascendant
    base = calculate_kp_layer(positions, ascendant_longitude, julian_day)
    base_planets = base["planetary_lords"]
    base_cusps = base["cusp_lords"]
    changes = []
    for offset in (-1, 1):
        shifted_jd = julian_day + offset / 86400.0
        shifted_ayanamsa = ayanamsa(shifted_jd)
        shifted_positions = {
            planet: norm(value - shifted_ayanamsa)
            for planet, value in planetary_longitudes(shifted_jd).items()
        }
        shifted_asc = norm(calc_ascendant(shifted_jd, latitude, longitude) - shifted_ayanamsa)
        shifted = calculate_kp_layer(shifted_positions, shifted_asc, shifted_jd)
        changed = []
        for planet, original in base_planets.items():
            other = shifted["planetary_lords"].get(planet, {})
            if (original["sub_lord"], original["sub_sub_lord"]) != (other.get("sub_lord"), other.get("sub_sub_lord")):
                changed.append({"item": planet, "from": original["sub_lord"] + "/" + original["sub_sub_lord"],
                                "to": str(other.get("sub_lord")) + "/" + str(other.get("sub_sub_lord"))})
        for original in base_cusps:
            other = shifted["cusp_lords"][original["house"] - 1]
            if (original["sub_lord"], original["sub_sub_lord"]) != (other["sub_lord"], other["sub_sub_lord"]):
                changed.append({"item": "Cusp " + str(original["house"]),
                                "from": original["sub_lord"] + "/" + original["sub_sub_lord"],
                                "to": other["sub_lord"] + "/" + other["sub_sub_lord"]})
        # Include all five ruling-planet roles in the same boundary audit.
        # This catches civil-weekday transitions as well as sign/star-lord changes.
        original_roles = base["ruling_planets"]["roles"]
        shifted_roles = shifted["ruling_planets"]["roles"]
        for role, original_lord in original_roles.items():
            shifted_lord = shifted_roles.get(role)
            if original_lord != shifted_lord:
                changed.append({
                    "item": "Ruling planet: " + role,
                    "from": original_lord,
                    "to": shifted_lord,
                })
        if changed:
            changes.append({"offset_seconds": offset, "changes": changed})
    return {
        "checked_offsets_seconds": [-1, 0, 1],
        "boundary_sensitive": bool(changes),
        "changes": changes,
        "note": "A one-second adjustment crosses at least one KP sub/sub-sub boundary." if changes
                else "No KP sub/sub-sub boundary crossing detected within one second.",
    }
