"""Explicit bridge from tropical house-system cusps to sidereal bhava madhyas."""
from math import isfinite

from core.house_systems import placidus_house_cusps
from core.kundali_house_geometry import validate_house_cusps
from core.shadbala_engine import calculate_dig_bala_from_bhava_midpoints


def tropical_cusps_to_sidereal(tropical_cusps, ayanamsha_degrees):
    """Convert a complete tropical cusp mapping to sidereal longitudes.

    The caller is responsible for supplying the chosen ayanamsha convention
    and value for the same epoch. The value is subtracted once from each cusp.
    """
    if not isinstance(tropical_cusps, dict) or set(tropical_cusps) != set(range(1, 13)):
        raise ValueError("tropical_cusps must contain exactly house numbers 1 through 12.")
    if isinstance(ayanamsha_degrees, bool) or not isinstance(ayanamsha_degrees, (int, float)):
        raise TypeError("ayanamsha_degrees must be numeric.")
    ayanamsha = float(ayanamsha_degrees)
    if not isfinite(ayanamsha):
        raise ValueError("ayanamsha_degrees must be finite.")
    tropical = []
    for house in range(1, 13):
        value = tropical_cusps[house]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"House {house} cusp must be numeric.")
        value = float(value)
        if not isfinite(value):
            raise ValueError(f"House {house} cusp must be finite.")
        tropical.append(value % 360.0)
    geometry = validate_house_cusps(tropical)
    if not geometry["valid"]:
        raise ValueError("Invalid tropical cusp geometry: " + "; ".join(geometry["errors"]))
    sidereal = {
        house: (tropical[house - 1] - ayanamsha) % 360.0
        for house in range(1, 13)
    }
    sidereal_geometry = validate_house_cusps([sidereal[h] for h in range(1, 13)])
    if not sidereal_geometry["valid"]:
        raise ValueError("Sidereal cusp conversion produced invalid geometry.")
    return {
        "cusps": sidereal,
        "coordinate_frame": "sidereal_ecliptic_longitude",
        "conversion": "tropical_longitude_minus_supplied_ayanamsha",
        "ayanamsha_degrees": ayanamsha,
        "house_geometry": sidereal_geometry,
        "limitations": [
            "The caller must ensure the ayanamsha convention and epoch match the tropical cusp epoch.",
            "This bridge does not calculate or select an ayanamsha model.",
            "Placidus may be undefined at circumpolar latitudes; no fallback house system is applied.",
        ],
    }


def placidus_sidereal_bhava_madhyas(julian_day, latitude, longitude, ayanamsha_degrees):
    """Calculate tropical Placidus cusps and convert them to sidereal madhyas."""
    tropical = placidus_house_cusps(julian_day, latitude, longitude)
    converted = tropical_cusps_to_sidereal(tropical, ayanamsha_degrees)
    converted["house_system"] = "Placidus"
    converted["tropical_cusps"] = tropical
    return converted


def calculate_placidus_dig_bala(
    planetary_sidereal_longitudes, julian_day, latitude, longitude, ayanamsha_degrees
):
    """Calculate Dig Bala from Placidus bhava madhyas in the sidereal frame."""
    cusps = placidus_sidereal_bhava_madhyas(
        julian_day, latitude, longitude, ayanamsha_degrees
    )
    result = calculate_dig_bala_from_bhava_midpoints(
        planetary_sidereal_longitudes, cusps["cusps"]
    )
    return {
        "system": "Dig Bala",
        "house_system": "Placidus",
        "coordinate_frame": "sidereal_ecliptic_longitude",
        "ayanamsha_degrees": cusps["ayanamsha_degrees"],
        "bhava_madhyas": cusps["cusps"],
        "planets": result,
        "limitations": cusps["limitations"],
    }
