"""Traceable KP-style significator evidence derived from calculated star lords."""
from collections import defaultdict


def build_significator_evidence(planetary_lords, significators, cusp_lords):
    """Expose direct and nakshatra-star occupancy/ownership evidence.

    This is calculation provenance, not a claim of universally agreed KP
    judgement rules. House ownership inherits the caller's cusp model.
    """
    if not isinstance(planetary_lords, dict) or not isinstance(significators, dict):
        raise TypeError("Planetary KP lord and significator maps must be dictionaries.")
    if not isinstance(cusp_lords, (list, tuple)) or len(cusp_lords) != 12:
        raise ValueError("Exactly twelve calculated cusp records are required.")

    def houses_for(planets):
        occupied, owned = set(), set()
        for name in planets:
            row = significators.get(name, {})
            if row.get("occupied_house") is not None:
                occupied.add(int(row["occupied_house"]))
            owned.update(int(h) for h in row.get("owned_houses", ()))
        return sorted(occupied), sorted(owned)

    planetary = {}
    for planet in sorted(planetary_lords):
        direct = significators.get(planet, {})
        star_lord = planetary_lords[planet].get("nakshatra_lord")
        star_planets = [star_lord] if star_lord in significators else []
        star_occupied, star_owned = houses_for(star_planets)
        direct_occupied = ([int(direct["occupied_house"])]
                           if direct.get("occupied_house") is not None else [])
        direct_owned = sorted(int(h) for h in direct.get("owned_houses", ()))
        sub_sub_lord = planetary_lords[planet].get("sub_sub_lord")
        sub_sub_planets = [sub_sub_lord] if sub_sub_lord in significators else []
        sub_sub_occupied, sub_sub_owned = houses_for(sub_sub_planets)
        planetary[planet] = {
            "direct_occupied_houses": direct_occupied,
            "direct_owned_houses": direct_owned,
            "nakshatra_lord": planetary_lords[planet].get("nakshatra_lord"),
            "sub_lord": planetary_lords[planet].get("sub_lord"),
            "sub_sub_lord": sub_sub_lord,
            "planets_in_this_planet_star": star_planets,
            "star_occupancy_houses": star_occupied,
            "star_ownership_houses": star_owned,
            "sub_sub_lord_occupied_houses": sub_sub_occupied,
            "sub_sub_lord_owned_houses": sub_sub_owned,
            "evidence_house_union": sorted(set(
                direct_occupied + direct_owned + star_occupied + star_owned
                + sub_sub_occupied + sub_sub_owned
            )),
        }

    cusps = []
    for cusp in cusp_lords:
        sub_lord = cusp.get("sub_lord")
        sub_details = planetary_lords.get(sub_lord, {})
        sub_row = significators.get(sub_lord, {})
        sub_star_lord = sub_details.get("nakshatra_lord")
        star_planets = [sub_star_lord] if sub_star_lord in significators else []
        star_occupied, star_owned = houses_for(star_planets)
        sub_occupied = ([int(sub_row["occupied_house"])]
                        if sub_row.get("occupied_house") is not None else [])
        sub_owned = sorted(int(h) for h in sub_row.get("owned_houses", ()))
        sub_sub_lord = cusp.get("sub_sub_lord")
        sub_sub_details = planetary_lords.get(sub_sub_lord, {})
        sub_sub_row = significators.get(sub_sub_lord, {})
        sub_sub_star_lord = sub_sub_details.get("nakshatra_lord")
        sub_sub_star_planets = [sub_sub_star_lord] if sub_sub_star_lord in significators else []
        sub_sub_star_occupied, sub_sub_star_owned = houses_for(sub_sub_star_planets)
        sub_sub_occupied = ([int(sub_sub_row["occupied_house"])]
                            if sub_sub_row.get("occupied_house") is not None else [])
        sub_sub_owned = sorted(int(h) for h in sub_sub_row.get("owned_houses", ()))
        cusps.append({
            "house": int(cusp["house"]),
            "cusp_longitude": float(cusp["longitude"]),
            "cusp_star_lord": cusp.get("nakshatra_lord"),
            "cusp_sub_lord": sub_lord,
            "sub_lord_star_lord": sub_details.get("nakshatra_lord"),
            "sub_lord_occupied_houses": sub_occupied,
            "sub_lord_owned_houses": sub_owned,
            "planets_in_sub_lord_star": star_planets,
            "star_occupied_houses": star_occupied,
            "star_owned_houses": star_owned,
            "cusp_sub_sub_lord": sub_sub_lord,
            "sub_sub_lord_star_lord": sub_sub_star_lord,
            "sub_sub_lord_occupied_houses": sub_sub_occupied,
            "sub_sub_lord_owned_houses": sub_sub_owned,
            "planets_in_sub_sub_lord_star": sub_sub_star_planets,
            "sub_sub_star_occupied_houses": sub_sub_star_occupied,
            "sub_sub_star_owned_houses": sub_sub_star_owned,
            "linked_houses": sorted(set(
                sub_occupied + sub_owned + star_occupied + star_owned
                + sub_sub_occupied + sub_sub_owned
                + sub_sub_star_occupied + sub_sub_star_owned
            )),
        })
    return {
        "planetary": planetary,
        "cusps": cusps,
        "method": "Traceable direct occupancy/ownership and nakshatra-star occupancy/ownership evidence.",
        "limitations": [
            "House ownership and occupancy inherit the current equal-house sign-ruler approximation.",
            "Sub-sub-lord evidence is included when supplied by the upstream KP calculation; missing sub-sub-lords are not inferred.",
            "This evidence table does not implement a universally agreed event-judgement hierarchy.",
            "Use it as calculation provenance, not as a deterministic prediction or certified full-KP result.",
        ],
    }
