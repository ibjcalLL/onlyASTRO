"""Validated Shadbala component ledger for JyotiSangam.

This module aggregates explicitly supplied classical bala components. It does
not derive Sthana, Dig, Kala, Cheshta or Drik Bala from chart geometry; callers
must supply independently calculated component values in virupas.
"""
from math import isfinite

from core.drekkana_bala import calculate_drekkana_bala

COMPONENTS = (
    "sthana_bala",
    "dig_bala",
    "kala_bala",
    "cheshta_bala",
    "naisargika_bala",
    "drik_bala",
)

# Traditional minimum total Shadbala requirements, expressed in rupas.
MINIMUM_RUPAS = {
    "Sun": 6.5,
    "Moon": 6.0,
    "Mars": 5.0,
    "Mercury": 7.0,
    "Jupiter": 6.5,
    "Venus": 5.5,
    "Saturn": 5.0,
}


def calculate_shadbala(component_inputs):
    """Validate and total six supplied component values for each classical planet.

    Input shape: {planet: {component_name: virupas, ...}, ...}.
    Every classical planet and all six components are mandatory. Additional
    planets/components are rejected to prevent accidental mixed conventions.
    """
    if not isinstance(component_inputs, dict):
        raise TypeError("component_inputs must be a mapping.")
    missing_planets = sorted(set(MINIMUM_RUPAS) - set(component_inputs))
    extra_planets = sorted(set(component_inputs) - set(MINIMUM_RUPAS))
    if missing_planets or extra_planets:
        details = []
        if missing_planets:
            details.append("missing planets: " + ", ".join(missing_planets))
        if extra_planets:
            details.append("unsupported planets: " + ", ".join(extra_planets))
        raise ValueError("; ".join(details))

    results = {}
    for planet in MINIMUM_RUPAS:
        values = component_inputs[planet]
        if not isinstance(values, dict):
            raise TypeError(f"{planet} component values must be a mapping.")
        missing = sorted(set(COMPONENTS) - set(values))
        extra = sorted(set(values) - set(COMPONENTS))
        if missing or extra:
            details = []
            if missing:
                details.append("missing components: " + ", ".join(missing))
            if extra:
                details.append("unsupported components: " + ", ".join(extra))
            raise ValueError(f"{planet}: " + "; ".join(details))
        checked = {}
        for component in COMPONENTS:
            value = values[component]
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"{planet} {component} must be numeric virupas.")
            value = float(value)
            if not isfinite(value):
                raise ValueError(f"{planet} {component} must be finite.")
            if component != "drik_bala" and value < 0:
                raise ValueError(f"{planet} {component} must be non-negative.")
            checked[component] = value
        total_virupas = sum(checked.values())
        total_rupas = total_virupas / 60.0
        minimum = MINIMUM_RUPAS[planet]
        results[planet] = {
            "components_virupas": checked,
            "total_virupas": round(total_virupas, 4),
            "total_rupas": round(total_rupas, 4),
            "minimum_required_rupas": minimum,
            "minimum_met": total_rupas >= minimum,
            "ratio_to_minimum": round(total_rupas / minimum, 4),
        }
    return {
        "system": "Shadbala",
        "unit": "virupa (60 virupas = 1 rupa)",
        "component_names": COMPONENTS,
        "planets": results,
        "method_note": (
            "Totals aggregate six caller-supplied component values; no component "
            "is calculated by this module. Minimum thresholds are traditional "
            "reference values and may vary by textual convention."
        ),
        "limitations": [
            "Component calculation and source-convention validation are not implemented here.",
            "Do not interpret the minimum_met flag as a scientific measurement or a prediction.",
        ],
    }


# Classical natural-strength values in virupas. The descending sequence is
# Sun, Moon, Venus, Jupiter, Mercury, Mars, Saturn, in sevenths of 60.
# These are fixed traditional values, not measurements derived from a chart.
NAISARGIKA_BALA_VIRUPAS = {
    "Sun": 60.0,
    "Moon": 360.0 / 7.0,
    "Venus": 300.0 / 7.0,
    "Jupiter": 240.0 / 7.0,
    "Mercury": 180.0 / 7.0,
    "Mars": 120.0 / 7.0,
    "Saturn": 60.0 / 7.0,
}


def calculate_naisargika_bala():
    """Return the classical fixed natural-strength values in virupas and rupas.

    This implements only Naisargika Bala. It does not calculate the other five
    Shadbala components or a complete six-component total.
    """
    return {
        planet: {
            "virupas": round(value, 4),
            "rupas": round(value / 60.0, 4),
        }
        for planet, value in NAISARGIKA_BALA_VIRUPAS.items()
    }


# Sidereal exaltation longitudes (degrees), using the commonly applied
# classical exact exaltation points. Uchcha Bala is 0..60 virupas:
# 60 at exaltation, 0 at the opposite debilitation point.
EXALTATION_LONGITUDES = {
    "Sun": 10.0,
    "Moon": 33.0,
    "Mars": 298.0,
    "Mercury": 165.0,
    "Jupiter": 95.0,
    "Venus": 357.0,
    "Saturn": 200.0,
}


def calculate_uchcha_bala(planetary_longitudes):
    """Calculate the Uchcha Bala subcomponent from sidereal longitudes.

    Longitudes are degrees in the 0..360 zodiac. Returns values in virupas
    and rupas. This is one Sthana Bala subcomponent, not full Sthana Bala.
    """
    if not isinstance(planetary_longitudes, dict):
        raise TypeError("planetary_longitudes must be a mapping.")
    missing = sorted(set(EXALTATION_LONGITUDES) - set(planetary_longitudes))
    extra = sorted(set(planetary_longitudes) - set(EXALTATION_LONGITUDES))
    if missing or extra:
        parts = []
        if missing:
            parts.append("missing planets: " + ", ".join(missing))
        if extra:
            parts.append("unsupported planets: " + ", ".join(extra))
        raise ValueError("; ".join(parts))

    result = {}
    for planet, exaltation in EXALTATION_LONGITUDES.items():
        longitude = planetary_longitudes[planet]
        if isinstance(longitude, bool) or not isinstance(longitude, (int, float)):
            raise TypeError(f"{planet} longitude must be numeric degrees.")
        longitude = float(longitude)
        if not isfinite(longitude):
            raise ValueError(f"{planet} longitude must be finite.")
        separation = abs((longitude - exaltation) % 360.0)
        distance = min(separation, 360.0 - separation)
        virupas = (180.0 - distance) / 3.0
        result[planet] = {
            "virupas": round(virupas, 4),
            "rupas": round(virupas / 60.0, 4),
            "angular_distance_from_exaltation": round(distance, 4),
        }
    return result


# Directional-strength reference: the traditional strongest kendra for each
# planet. The calculation below uses equal-house angular points derived from
# the ascendant; it is an explicitly labelled approximation, not a bhava-cusp
# or Sripati-house implementation.
DIG_BALA_STRONGEST_HOUSE = {
    "Sun": 10,
    "Moon": 4,
    "Mars": 10,
    "Mercury": 1,
    "Jupiter": 1,
    "Venus": 4,
    "Saturn": 7,
}


def calculate_dig_bala(planetary_longitudes, ascendant_longitude):
    """Calculate an equal-house directional-bala approximation in virupas.

    Each planet receives 60 virupas at its traditional strongest kendra and
    0 at the opposite kendra, with linear interpolation by shortest angular
    distance. House points are spaced by 30 degrees per sign-house from the
    ascendant. This does not substitute for Dig Bala calculated from validated
    bhava madhyas under a specified classical house convention.
    """
    if not isinstance(planetary_longitudes, dict):
        raise TypeError("planetary_longitudes must be a mapping.")
    missing = sorted(set(DIG_BALA_STRONGEST_HOUSE) - set(planetary_longitudes))
    extra = sorted(set(planetary_longitudes) - set(DIG_BALA_STRONGEST_HOUSE))
    if missing or extra:
        parts = []
        if missing:
            parts.append("missing planets: " + ", ".join(missing))
        if extra:
            parts.append("unsupported planets: " + ", ".join(extra))
        raise ValueError("; ".join(parts))
    if isinstance(ascendant_longitude, bool) or not isinstance(
        ascendant_longitude, (int, float)
    ):
        raise TypeError("ascendant_longitude must be numeric degrees.")
    ascendant_longitude = float(ascendant_longitude)
    if not isfinite(ascendant_longitude):
        raise ValueError("ascendant_longitude must be finite.")

    result = {}
    for planet, strongest_house in DIG_BALA_STRONGEST_HOUSE.items():
        longitude = planetary_longitudes[planet]
        if isinstance(longitude, bool) or not isinstance(longitude, (int, float)):
            raise TypeError(f"{planet} longitude must be numeric degrees.")
        longitude = float(longitude)
        if not isfinite(longitude):
            raise ValueError(f"{planet} longitude must be finite.")
        strongest_longitude = (ascendant_longitude + (strongest_house - 1) * 30.0) % 360.0
        separation = abs((longitude - strongest_longitude) % 360.0)
        distance = min(separation, 360.0 - separation)
        virupas = 60.0 * (180.0 - distance) / 180.0
        result[planet] = {
            "virupas": round(virupas, 4),
            "rupas": round(virupas / 60.0, 4),
            "strongest_house": strongest_house,
            "angular_distance_from_strongest_point": round(distance, 4),
            "method": "equal_house_ascendant_approximation",
        }
    return result


# Sthana Bala positional-strength grouping by whole-sign house category.
# Kendra: 1/4/7/10; Panaphara: 2/5/8/11; Apoklima: 3/6/9/12.
KENDRA_BALA_HOUSE_POINTS = {
    1: 60.0, 4: 60.0, 7: 60.0, 10: 60.0,
    2: 30.0, 5: 30.0, 8: 30.0, 11: 30.0,
    3: 15.0, 6: 15.0, 9: 15.0, 12: 15.0,
}


def calculate_kendra_bala(planetary_longitudes, ascendant_longitude):
    """Calculate the Kendra/Panaphara/Apoklima Sthana Bala subcomponent.

    Uses whole-sign houses: house 1 begins at the ascendant's zodiac sign.
    Traditional grouping values are 60, 30 and 15 virupas respectively.
    This is one Sthana Bala subcomponent only, not complete Sthana Bala.
    """
    if not isinstance(planetary_longitudes, dict):
        raise TypeError("planetary_longitudes must be a mapping.")
    missing = sorted(set(DIG_BALA_STRONGEST_HOUSE) - set(planetary_longitudes))
    extra = sorted(set(planetary_longitudes) - set(DIG_BALA_STRONGEST_HOUSE))
    if missing or extra:
        parts = []
        if missing:
            parts.append("missing planets: " + ", ".join(missing))
        if extra:
            parts.append("unsupported planets: " + ", ".join(extra))
        raise ValueError("; ".join(parts))
    if isinstance(ascendant_longitude, bool) or not isinstance(
        ascendant_longitude, (int, float)
    ):
        raise TypeError("ascendant_longitude must be numeric degrees.")
    ascendant_longitude = float(ascendant_longitude)
    if not isfinite(ascendant_longitude):
        raise ValueError("ascendant_longitude must be finite.")

    ascendant_sign = int((ascendant_longitude % 360.0) // 30.0)
    result = {}
    for planet in DIG_BALA_STRONGEST_HOUSE:
        longitude = planetary_longitudes[planet]
        if isinstance(longitude, bool) or not isinstance(longitude, (int, float)):
            raise TypeError(f"{planet} longitude must be numeric degrees.")
        longitude = float(longitude)
        if not isfinite(longitude):
            raise ValueError(f"{planet} longitude must be finite.")
        planet_sign = int((longitude % 360.0) // 30.0)
        house = (planet_sign - ascendant_sign) % 12 + 1
        virupas = KENDRA_BALA_HOUSE_POINTS[house]
        category = (
            "kendra" if house in (1, 4, 7, 10)
            else "panaphara" if house in (2, 5, 8, 11)
            else "apoklima"
        )
        result[planet] = {
            "house": house,
            "house_category": category,
            "virupas": virupas,
            "rupas": round(virupas / 60.0, 4),
            "method": "whole_sign_house_grouping",
        }
    return result



# Classical planet categories for Ojhayugma Bala. The five male/neutral
# planets gain strength in odd signs; Moon and Venus gain strength in even signs.
OJHAYUGMA_EVEN_PLANETS = {"Moon", "Venus"}


def calculate_ojhayugma_bala(planetary_longitudes):
    """Calculate Ojhayugma Bala from D1 Rasi and derived D9 Navamsa signs.

    Each matching parity contributes 15 virupas: Moon and Venus seek even
    signs; the other five classical planets seek odd signs. Maximum is 30.
    Navamsa is derived from the longitude using the standard 3°20' divisions.
    """
    if not isinstance(planetary_longitudes, dict):
        raise TypeError("planetary_longitudes must be a mapping.")
    missing = sorted(set(EXALTATION_LONGITUDES) - set(planetary_longitudes))
    extra = sorted(set(planetary_longitudes) - set(EXALTATION_LONGITUDES))
    if missing or extra:
        parts = []
        if missing:
            parts.append("missing planets: " + ", ".join(missing))
        if extra:
            parts.append("unsupported planets: " + ", ".join(extra))
        raise ValueError("; ".join(parts))

    result = {}
    for planet in EXALTATION_LONGITUDES:
        longitude = planetary_longitudes[planet]
        if isinstance(longitude, bool) or not isinstance(longitude, (int, float)):
            raise TypeError(f"{planet} longitude must be numeric degrees.")
        longitude = float(longitude)
        if not isfinite(longitude):
            raise ValueError(f"{planet} longitude must be finite.")
        normalized = longitude % 360.0
        sign_index = int(normalized // 30.0)
        degree_in_sign = normalized % 30.0
        navamsa_part = min(8, int(degree_in_sign / (30.0 / 9.0)))
        navamsa_sign_index = (sign_index * 9 + navamsa_part) % 12
        wants_even = planet in OJHAYUGMA_EVEN_PLANETS
        rasi_even = sign_index % 2 == 1
        navamsa_even = navamsa_sign_index % 2 == 1
        rasi_points = 15.0 if rasi_even == wants_even else 0.0
        navamsa_points = 15.0 if navamsa_even == wants_even else 0.0
        total = rasi_points + navamsa_points
        result[planet] = {
            "rasi_sign_index": sign_index,
            "rasi_parity": "even" if rasi_even else "odd",
            "rasi_virupas": rasi_points,
            "navamsa_sign_index": navamsa_sign_index,
            "navamsa_parity": "even" if navamsa_even else "odd",
            "navamsa_virupas": navamsa_points,
            "virupas": total,
            "rupas": round(total / 60.0, 4),
            "method": "classical_d1_d9_odd_even_parity",
        }
    return result

def calculate_partial_sthana_bala(planetary_longitudes, ascendant_longitude):
    """Aggregate the currently implemented Sthana Bala subcomponents.

    The subtotal includes Uchcha Bala, Kendradi Bala (whole-sign grouping),
    Ojhayugma Bala and the convention-labelled Drekkana Bala component. It
    remains incomplete because Saptavargaja Bala is not yet calculated.
    """
    uchcha = calculate_uchcha_bala(planetary_longitudes)
    kendradi = calculate_kendra_bala(planetary_longitudes, ascendant_longitude)
    ojhayugma = calculate_ojhayugma_bala(planetary_longitudes)
    drekkana = calculate_drekkana_bala(planetary_longitudes)
    planets = {}
    for planet in EXALTATION_LONGITUDES:
        uchcha_virupas = uchcha[planet]["virupas"]
        kendradi_virupas = kendradi[planet]["virupas"]
        ojhayugma_virupas = ojhayugma[planet]["virupas"]
        drekkana_virupas = drekkana["planets"][planet]["virupas"]
        subtotal = (
            uchcha_virupas + kendradi_virupas
            + ojhayugma_virupas + drekkana_virupas
        )
        planets[planet] = {
            "uchcha_bala_virupas": uchcha_virupas,
            "kendradi_bala_virupas": kendradi_virupas,
            "ojhayugma_bala_virupas": ojhayugma_virupas,
            "drekkana_bala_virupas": drekkana_virupas,
            "partial_sthana_bala_virupas": round(subtotal, 4),
            "partial_sthana_bala_rupas": round(subtotal / 60.0, 4),
            "complete": False,
            "missing_subcomponents": ["saptavargaja_bala"],
        }
    return {
        "system": "Sthana Bala",
        "status": "partial",
        "unit": "virupa (60 virupas = 1 rupa)",
        "included_subcomponents": [
            "uchcha_bala", "kendradi_bala", "ojhayugma_bala", "drekkana_bala"
        ],
        "missing_subcomponents": ["saptavargaja_bala"],
        "planets": planets,
        "method_note": (
            "This is an explicitly incomplete subtotal of Uchcha, whole-sign "
            "Kendradi, Ojhayugma and convention-labelled Drekkana Bala. It must not be presented as complete "
            "Sthana Bala or added to a complete Shadbala total."
        ),
    }


def calculate_sthana_bala(planetary_longitudes, ascendant_longitude,
                          varga_classifications):
    """Calculate the five-subcomponent Sthana Bala when dignity labels are supplied.

    The seven varga placements must already be calculated and classified by a
    separately validated divisional-chart and friendship engine. This function
    aggregates Uchcha, Saptavargaja, Ojhayugma, Kendradi and Drekkana Bala; it
    does not claim to calculate the other five Shadbala components.
    """
    from core.saptavargaja_bala import calculate_saptavargaja_bala

    uchcha = calculate_uchcha_bala(planetary_longitudes)
    kendradi = calculate_kendra_bala(planetary_longitudes, ascendant_longitude)
    ojhayugma = calculate_ojhayugma_bala(planetary_longitudes)
    drekkana = calculate_drekkana_bala(planetary_longitudes)
    saptavargaja = calculate_saptavargaja_bala(varga_classifications)

    planets = {}
    for planet in EXALTATION_LONGITUDES:
        parts = {
            "uchcha_bala": uchcha[planet]["virupas"],
            "saptavargaja_bala": saptavargaja["planets"][planet]["total_virupas"],
            "ojhayugma_bala": ojhayugma[planet]["virupas"],
            "kendradi_bala": kendradi[planet]["virupas"],
            "drekkana_bala": drekkana["planets"][planet]["virupas"],
        }
        total = sum(parts.values())
        planets[planet] = {
            "components_virupas": parts,
            "total_virupas": round(total, 4),
            "total_rupas": round(total / 60.0, 4),
            "complete": True,
        }
    return {
        "system": "Sthana Bala",
        "status": "complete_for_supplied_varga_classifications",
        "unit": "virupa (60 virupas = 1 rupa)",
        "included_subcomponents": [
            "uchcha_bala", "saptavargaja_bala", "ojhayugma_bala",
            "kendradi_bala", "drekkana_bala"
        ],
        "planets": planets,
        "method_note": (
            "All five Sthana Bala subcomponents are aggregated. Saptavargaja "
            "dignity classifications are supplied inputs, not inferred here. "
            "Kendradi uses the existing whole-sign convention; this result is "
            "not a complete six-component Shadbala calculation."
        ),
        "limitations": [
            "Divisional placements and friendship/dignity classifications must be independently validated.",
            "Dig, Kala, Cheshta and Drik Bala remain outside this Sthana Bala result.",
        ],
    }


def calculate_dig_bala_from_bhava_midpoints(planetary_longitudes, bhava_midpoints):
    """Calculate Dig Bala against supplied, validated bhava madhya longitudes.

    bhava_midpoints must map all twelve integer house numbers (1..12) to
    sidereal longitudes in degrees. Each planet is evaluated against its
    traditional strongest house midpoint: Sun/Mars=10, Moon/Venus=4,
    Mercury/Jupiter=1 and Saturn=7. The linear angular-distance rule yields
    60 virupas at the strongest midpoint and 0 at its opposite. This function
    deliberately does not calculate house cusps or choose a house system.
    """
    if not isinstance(planetary_longitudes, dict):
        raise TypeError("planetary_longitudes must be a mapping.")
    if set(planetary_longitudes) != set(DIG_BALA_STRONGEST_HOUSE):
        missing = sorted(set(DIG_BALA_STRONGEST_HOUSE) - set(planetary_longitudes))
        extra = sorted(set(planetary_longitudes) - set(DIG_BALA_STRONGEST_HOUSE))
        details = []
        if missing:
            details.append("missing planets: " + ", ".join(missing))
        if extra:
            details.append("unsupported planets: " + ", ".join(extra))
        raise ValueError("; ".join(details))
    if not isinstance(bhava_midpoints, dict) or set(bhava_midpoints) != set(range(1, 13)):
        raise ValueError("bhava_midpoints must contain exactly house numbers 1 through 12.")

    checked_midpoints = {}
    for house, raw in bhava_midpoints.items():
        if isinstance(raw, bool) or not isinstance(raw, (int, float)):
            raise TypeError(f"bhava midpoint {house} must be numeric degrees.")
        value = float(raw)
        if not isfinite(value):
            raise ValueError(f"bhava midpoint {house} must be finite.")
        checked_midpoints[house] = value % 360.0

    result = {}
    for planet, strongest_house in DIG_BALA_STRONGEST_HOUSE.items():
        raw = planetary_longitudes[planet]
        if isinstance(raw, bool) or not isinstance(raw, (int, float)):
            raise TypeError(f"{planet} longitude must be numeric degrees.")
        longitude = float(raw)
        if not isfinite(longitude):
            raise ValueError(f"{planet} longitude must be finite.")
        midpoint = checked_midpoints[strongest_house]
        separation = abs((longitude % 360.0 - midpoint) % 360.0)
        distance = min(separation, 360.0 - separation)
        virupas = 60.0 * (180.0 - distance) / 180.0
        result[planet] = {
            "virupas": round(virupas, 4),
            "rupas": round(virupas / 60.0, 4),
            "strongest_house": strongest_house,
            "bhava_madhya_longitude": round(midpoint, 8),
            "angular_distance_from_strongest_midpoint": round(distance, 8),
            "method": "supplied_bhava_madhya_linear_angular_distance",
        }
    return result


def calculate_shadbala_with_derived_naisargika(component_inputs):
    """Calculate six-component totals while deriving fixed Naisargika Bala.

    Input must provide exactly the five chart-dependent components for each
    classical planet, in virupas. Naisargika Bala is filled from the fixed
    classical table in this module, so callers cannot accidentally override
    it with a chart-dependent value. The other five components remain
    caller-supplied and are not independently calculated here.
    """
    if not isinstance(component_inputs, dict):
        raise TypeError("component_inputs must be a mapping.")
    expected_planets = set(MINIMUM_RUPAS)
    if set(component_inputs) != expected_planets:
        missing = sorted(expected_planets - set(component_inputs))
        extra = sorted(set(component_inputs) - expected_planets)
        details = []
        if missing:
            details.append("missing planets: " + ", ".join(missing))
        if extra:
            details.append("unsupported planets: " + ", ".join(extra))
        raise ValueError("; ".join(details))

    chart_dependent = set(COMPONENTS) - {"naisargika_bala"}
    completed = {}
    for planet, supplied in component_inputs.items():
        if not isinstance(supplied, dict):
            raise TypeError(f"{planet} component values must be a mapping.")
        if set(supplied) != chart_dependent:
            missing = sorted(chart_dependent - set(supplied))
            extra = sorted(set(supplied) - chart_dependent)
            details = []
            if missing:
                details.append("missing components: " + ", ".join(missing))
            if extra:
                details.append("unsupported components: " + ", ".join(extra))
            raise ValueError(f"{planet}: " + "; ".join(details))
        completed[planet] = dict(supplied)
        completed[planet]["naisargika_bala"] = NAISARGIKA_BALA_VIRUPAS[planet]

    result = calculate_shadbala(completed)
    result["method_note"] = (
        "Naisargika Bala is derived from the fixed classical seven-planet "
        "table. Sthana, Dig, Kala, Cheshta and Drik Bala are caller-supplied; "
        "this wrapper does not calculate those five components."
    )
    result["derived_components"] = {
        "naisargika_bala": {
            "source": "classical_fixed_natural_strength_table",
            "unit": "virupas",
            "values": dict(NAISARGIKA_BALA_VIRUPAS),
        }
    }
    result["limitations"] = [
        "Five chart-dependent Shadbala components remain caller-supplied.",
        "This wrapper does not establish independent textual validation of the selected classical convention.",
    ]
    return result



def calculate_shadbala_with_derived_dig_and_naisargika(
    component_inputs, planetary_longitudes, bhava_midpoints
):
    """Derive Dig and Naisargika Bala before aggregating all six components.

    component_inputs must contain exactly the four remaining component values
    (Sthana, Kala, Cheshta and Drik) for each of the seven classical planets.
    Dig Bala is calculated from caller-supplied planetary longitudes and all
    twelve validated bhava midpoints; Naisargika Bala uses the fixed table.
    Bhava midpoints must already have been calculated under the caller's
    selected and documented house convention.
    """
    if not isinstance(component_inputs, dict):
        raise TypeError("component_inputs must be a mapping.")
    chart_components = {
        component for component in COMPONENTS
        if component not in ("dig_bala", "naisargika_bala")
    }
    missing_planets = sorted(set(MINIMUM_RUPAS) - set(component_inputs))
    extra_planets = sorted(set(component_inputs) - set(MINIMUM_RUPAS))
    if missing_planets or extra_planets:
        details = []
        if missing_planets:
            details.append("missing planets: " + ", ".join(missing_planets))
        if extra_planets:
            details.append("unsupported planets: " + ", ".join(extra_planets))
        raise ValueError("; ".join(details))

    dig = calculate_dig_bala_from_bhava_midpoints(
        planetary_longitudes, bhava_midpoints
    )
    complete = {}
    for planet in MINIMUM_RUPAS:
        values = component_inputs[planet]
        if not isinstance(values, dict):
            raise TypeError(f"{planet} component values must be a mapping.")
        missing = sorted(chart_components - set(values))
        extra = sorted(set(values) - chart_components)
        if missing or extra:
            details = []
            if missing:
                details.append("missing components: " + ", ".join(missing))
            if extra:
                details.append("unsupported components: " + ", ".join(extra))
            raise ValueError(f"{planet}: " + "; ".join(details))
        complete[planet] = dict(values)
        complete[planet]["dig_bala"] = dig[planet]["virupas"]
        complete[planet]["naisargika_bala"] = NAISARGIKA_BALA_VIRUPAS[planet]

    result = calculate_shadbala(complete)
    result["derived_components"] = {
        "dig_bala": {
            "source": "supplied_bhava_midpoints",
            "method": "linear_strength_from_traditional_strongest_bhava_midpoint",
            "details": dig,
        },
        "naisargika_bala": {
            "source": "classical_fixed_natural_strength_table",
            "values_virupas": dict(NAISARGIKA_BALA_VIRUPAS),
        },
    }
    result["method_note"] = (
        "Dig Bala is derived from caller-supplied bhava midpoints; Naisargika "
        "Bala is derived from the fixed classical table. Sthana, Kala, "
        "Cheshta and Drik Bala remain caller-supplied."
    )
    result["limitations"] = [
        "Bhava midpoint accuracy and house convention are external inputs.",
        "Sthana, Kala, Cheshta and Drik Bala are not calculated by this wrapper.",
        "Traditional rules and strength conventions can vary by source.",
        "Minimum-strength flags are traditional reference comparisons, not scientific measurements.",
    ]
    return result


def calculate_shadbala_from_chart_strength_inputs(
    planetary_longitudes, ascendant_longitude, bhava_midpoints, varga_classifications,
    kala_bala_inputs, cheshta_bala_inputs, drik_bala_inputs
):
    """Derive Sthana, Dig and Naisargika; accept the remaining three totals.

    The Sthana Bala engine consumes supplied seven-varga dignity
    classifications. Dig Bala consumes supplied bhava midpoints. Kala,
    Cheshta and Drik Bala remain independently calculated caller inputs.
    This function therefore provides a chart-strength integration boundary,
    not a claim that all six components are calculated internally.
    """
    sthana = calculate_sthana_bala(
        planetary_longitudes, ascendant_longitude,
        varga_classifications
    )
    dig = calculate_dig_bala_from_bhava_midpoints(
        planetary_longitudes, bhava_midpoints
    )
    expected = set(MINIMUM_RUPAS)
    supplied_groups = {
        "kala_bala": kala_bala_inputs,
        "cheshta_bala": cheshta_bala_inputs,
        "drik_bala": drik_bala_inputs,
    }
    for name, values in supplied_groups.items():
        if not isinstance(values, dict):
            raise TypeError(f"{name} inputs must be a mapping.")
        if set(values) != expected:
            missing = sorted(expected - set(values))
            extra = sorted(set(values) - expected)
            details = []
            if missing:
                details.append("missing planets: " + ", ".join(missing))
            if extra:
                details.append("unsupported planets: " + ", ".join(extra))
            raise ValueError(f"{name}: " + "; ".join(details))

    completed = {}
    for planet in MINIMUM_RUPAS:
        completed[planet] = {
            "sthana_bala": sthana["planets"][planet]["total_virupas"],
            "dig_bala": dig[planet]["virupas"],
            "kala_bala": kala_bala_inputs[planet],
            "cheshta_bala": cheshta_bala_inputs[planet],
            "naisargika_bala": NAISARGIKA_BALA_VIRUPAS[planet],
            "drik_bala": drik_bala_inputs[planet],
        }
    result = calculate_shadbala(completed)
    result["derived_components"] = {
        "sthana_bala": {
            "source": "calculate_sthana_bala",
            "details": sthana,
        },
        "dig_bala": {
            "source": "supplied_bhava_midpoints",
            "details": dig,
        },
        "naisargika_bala": {
            "source": "classical_fixed_natural_strength_table",
            "values_virupas": dict(NAISARGIKA_BALA_VIRUPAS),
        },
    }
    result["method_note"] = (
        "Sthana Bala is calculated from planetary longitudes and supplied "
        "varga dignity classifications; Dig Bala is calculated from supplied "
        "bhava midpoints; Naisargika Bala uses the fixed classical table. "
        "Kala, Cheshta and Drik Bala remain caller-supplied."
    )
    result["limitations"] = [
        "The ascendant longitude is required for Kendradi Bala and must be supplied separately.",
        "Varga placements and dignity classifications must be independently validated.",
        "Bhava midpoint accuracy and house convention are external inputs.",
        "Kala, Cheshta and Drik Bala are not calculated by this integration function.",
        "Traditional rules and source conventions can vary.",
    ]
    return result


def calculate_shadbala_with_kala_factors(
    planetary_longitudes, ascendant_longitude, bhava_midpoints,
    varga_classifications, kala_factor_inputs, cheshta_bala_inputs,
    drik_bala_inputs, *, kala_convention
):
    """Integrate eight-factor Kala Bala aggregation into chart-level Shadbala.

    The eight Kala Bala factor values are validated and summed by the
    dedicated Kala Bala ledger. The factor formulas themselves remain
    upstream inputs and are not inferred here. Sthana, Dig and Naisargika
    follow the existing chart integration path; Cheshta and Drik remain
    explicit per-planet inputs.
    """
    from core.kala_bala_ledger import aggregate_kala_bala

    kala = aggregate_kala_bala(
        kala_factor_inputs, convention=kala_convention
    )
    kala_totals = {
        planet: row["total_virupas"]
        for planet, row in kala["planets"].items()
    }
    result = calculate_shadbala_from_chart_strength_inputs(
        planetary_longitudes, ascendant_longitude, bhava_midpoints,
        varga_classifications, kala_totals,
        cheshta_bala_inputs, drik_bala_inputs
    )
    result["derived_components"]["kala_bala"] = {
        "source": "eight_factor_kala_bala_ledger",
        "convention": kala["convention"],
        "factor_names": kala["factor_names"],
        "details": kala,
    }
    result["method_note"] += (
        " Kala Bala is aggregated from eight validated factor values; "
        "individual factor formulas remain caller-supplied."
    )
    result["limitations"].append(
        "Natonnata, Paksha, Tribhaga, Varsha, Masa, Vara, Hora and Ayana factor calculations remain upstream inputs."
    )
    return result



def calculate_shadbala_with_kala_calculations(
    planetary_longitudes, ascendant_longitude, bhava_midpoints,
    varga_classifications, kala_calculations, cheshta_bala_inputs,
    drik_bala_inputs, *, kala_convention=None, require_kala_provenance=False, require_kala_factor_bounds=False
):
    """Build chart-level Shadbala from individual Kala Bala calculators.

    The calculator pipeline must contain all eight factors. Missing factors
    remain missing and cause a clear error; they are never zero-filled.
    """
    from core.kala_bala_pipeline import assemble_kala_bala_calculations

    kala = assemble_kala_bala_calculations(
        kala_calculations, require_provenance=require_kala_provenance,
        require_factor_bounds=require_kala_factor_bounds,
    )
    if kala["status"] != "complete":
        raise ValueError(
            "complete eight-factor Kala Bala is required; missing: "
            + ", ".join(kala["missing_factors"])
        )
    if kala_convention is not None and kala_convention.strip() != kala["convention"]:
        raise ValueError("requested Kala Bala convention does not match calculator outputs.")
    factor_values = {
        planet: kala["planets"][planet]
        for planet in kala["planets"]
    }
    result = calculate_shadbala_with_kala_factors(
        planetary_longitudes, ascendant_longitude, bhava_midpoints,
        varga_classifications, factor_values, cheshta_bala_inputs,
        drik_bala_inputs, kala_convention=kala["convention"],
    )
    derived = result.setdefault("derived_components", {})
    kala_component = derived.setdefault("kala_bala", {})
    kala_component.update({
        "source": "calculator_pipeline",
        "status": kala["status"],
        "pipeline": kala,
    })
    result["method_note"] += " Individual Kala Bala calculator outputs passed through the convention-consistent pipeline."
    return result


def calculate_sthana_bala_with_provenance(
    planetary_longitudes, ascendant_longitude, varga_classifications, *,
    varga_convention, varga_source_reference, varga_classification_method
):
    """Calculate the five Sthana subcomponents and retain varga input provenance.

    The caller remains responsible for supplying independently validated
    seven-varga dignity classifications. This wrapper records their declared
    source and convention alongside the resulting Sthana Bala subtotal.
    """
    from core.saptavargaja_provenance import (
        calculate_saptavargaja_bala_with_provenance,
    )

    for field, value in (
        ("varga_convention", varga_convention),
        ("varga_source_reference", varga_source_reference),
        ("varga_classification_method", varga_classification_method),
    ):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} must be a non-empty string.")
    result = calculate_sthana_bala(
        planetary_longitudes, ascendant_longitude, varga_classifications
    )
    saptavargaja = calculate_saptavargaja_bala_with_provenance(
        varga_classifications,
        convention=varga_convention,
        source_reference=varga_source_reference,
        classification_method=varga_classification_method,
    )
    result["derived_components"] = {
        "saptavargaja_bala": {
            "source": "caller_supplied_varga_classifications",
            "details": saptavargaja,
        }
    }
    result["provenance"] = {
        "varga_convention": saptavargaja["provenance"]["convention"],
        "varga_source_reference": saptavargaja["provenance"]["source_reference"],
        "varga_classification_method": saptavargaja["provenance"]["classification_method"],
    }
    result["method_note"] += (
        " Saptavargaja input provenance is retained; placements and dignity "
        "classification are still supplied by the caller."
    )
    return result
