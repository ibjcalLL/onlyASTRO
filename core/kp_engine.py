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


def _division_lords(longitude, depth=3):
    """Return nakshatra lord and recursively nested Vimshottari sub-lords."""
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


def calculate_kp_layer(positions, ascendant_longitude, julian_day=None):
    """Calculate planetary and equal-house cusp KP layers with traceable limits."""
    planets = dict(positions)
    # Mean lunar node; Ketu is exactly opposite Rahu in this simplified layer.
    # The node is intentionally marked mean-node/approximate.
    rahu = norm(125.04452 - 0.0529538083 * ((julian_day or 2451545.0) - 2451545.0))
    planets.setdefault("Rahu", rahu)
    planets.setdefault("Ketu", norm(rahu + 180.0))
    planetary = {}
    for name, longitude in planets.items():
        details = _division_lords(longitude)
        details.update({"longitude": round(norm(longitude), 6), "sign": sign(longitude)})
        planetary[name] = details

    cusps = []
    for house in range(1, 13):
        cusp_lon = norm(ascendant_longitude + (house - 1) * 30.0)
        details = _division_lords(cusp_lon)
        details.update({"house": house, "longitude": round(cusp_lon, 6), "sign": sign(cusp_lon)})
        cusps.append(details)

    # KP-style planet significators: occupancy first, then ownership.
    # Equal-house cusp signs are used as transparent approximate house rulers.
    sign_rulers = {
        "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury",
        "Cancer": "Moon", "Leo": "Sun", "Virgo": "Mercury",
        "Libra": "Venus", "Scorpio": "Mars", "Sagittarius": "Jupiter",
        "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter",
    }
    significators = {}
    for planet, longitude in planets.items():
        occupied = min(12, int(norm(longitude - ascendant_longitude) // 30) + 1)
        owned = [c["house"] for c in cusps if sign_rulers[c["sign"]] == planet]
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
        "method": "KP-inspired Vimshottari star/sub/sub-sub divisions; equal-house cusps.",
        "limitations": (
            "Approximate planetary longitudes; mean node; equal-house cusps rather than "
            "Placidus KP cusps. Verify boundary-sensitive results with a precision ephemeris."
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
        if changed:
            changes.append({"offset_seconds": offset, "changes": changed})
    return {
        "checked_offsets_seconds": [-1, 0, 1],
        "boundary_sensitive": bool(changes),
        "changes": changes,
        "note": "A one-second adjustment crosses at least one KP sub/sub-sub boundary." if changes
                else "No KP sub/sub-sub boundary crossing detected within one second.",
    }
