import pytest

from core.shadbala_engine import COMPONENTS, MINIMUM_RUPAS, calculate_shadbala


def complete_inputs(value=60.0):
    return {
        planet: {component: value for component in COMPONENTS}
        for planet in MINIMUM_RUPAS
    }


def test_shadbala_aggregates_six_components_and_converts_rupas():
    inputs = complete_inputs(10.0)
    result = calculate_shadbala(inputs)
    sun = result["planets"]["Sun"]
    assert sun["total_virupas"] == 60.0
    assert sun["total_rupas"] == 1.0
    assert sun["components_virupas"]["sthana_bala"] == 10.0
    assert sun["minimum_met"] is False
    assert "no component is calculated" in result["method_note"]


def test_shadbala_checks_planet_specific_minimums():
    inputs = complete_inputs(60.0)
    result = calculate_shadbala(inputs)
    for planet, row in result["planets"].items():
        assert row["total_rupas"] == 6.0
        assert row["minimum_met"] is (6.0 >= MINIMUM_RUPAS[planet])


def test_shadbala_rejects_missing_planets_or_components():
    inputs = complete_inputs()
    del inputs["Saturn"]
    with pytest.raises(ValueError, match="missing planets"):
        calculate_shadbala(inputs)
    inputs = complete_inputs()
    del inputs["Sun"]["drik_bala"]
    with pytest.raises(ValueError, match="missing components"):
        calculate_shadbala(inputs)


@pytest.mark.parametrize("bad_value", [-1, float("nan"), float("inf"), True, "12"])
def test_shadbala_rejects_invalid_component_values(bad_value):
    inputs = complete_inputs()
    inputs["Moon"]["kala_bala"] = bad_value
    with pytest.raises((TypeError, ValueError)):
        calculate_shadbala(inputs)


def test_shadbala_rejects_extra_planets_and_components():
    inputs = complete_inputs()
    inputs["Pluto"] = {component: 1 for component in COMPONENTS}
    with pytest.raises(ValueError, match="unsupported planets"):
        calculate_shadbala(inputs)
    inputs = complete_inputs()
    inputs["Sun"]["invented_bala"] = 2
    with pytest.raises(ValueError, match="unsupported components"):
        calculate_shadbala(inputs)



def test_naisargika_bala_uses_classical_fixed_order_and_units():
    from core.shadbala_engine import (
        NAISARGIKA_BALA_VIRUPAS,
        calculate_naisargika_bala,
    )

    values = calculate_naisargika_bala()
    assert list(values) == [
        "Sun", "Moon", "Venus", "Jupiter", "Mercury", "Mars", "Saturn"
    ]
    assert values["Sun"] == {"virupas": 60.0, "rupas": 1.0}
    assert values["Moon"]["virupas"] == round(360 / 7, 4)
    assert values["Saturn"]["virupas"] == round(60 / 7, 4)
    assert sum(NAISARGIKA_BALA_VIRUPAS.values()) > 0
    assert all(row["rupas"] == round(row["virupas"] / 60, 4)
               for row in values.values())


def test_naisargika_bala_does_not_include_outer_planets():
    from core.shadbala_engine import calculate_naisargika_bala

    values = calculate_naisargika_bala()
    assert set(values) == set(MINIMUM_RUPAS)



def test_uchcha_bala_is_maximum_at_exaltation_and_zero_at_debilitation():
    from core.shadbala_engine import (
        EXALTATION_LONGITUDES,
        calculate_uchcha_bala,
    )

    exalted = calculate_uchcha_bala(EXALTATION_LONGITUDES)
    for row in exalted.values():
        assert row["virupas"] == 60.0
        assert row["rupas"] == 1.0
        assert row["angular_distance_from_exaltation"] == 0.0

    debilitated_positions = {
        planet: (longitude + 180.0) % 360.0
        for planet, longitude in EXALTATION_LONGITUDES.items()
    }
    debilitated = calculate_uchcha_bala(debilitated_positions)
    for row in debilitated.values():
        assert row["virupas"] == 0.0
        assert row["rupas"] == 0.0


def test_uchcha_bala_uses_shortest_angular_distance():
    from core.shadbala_engine import calculate_uchcha_bala

    positions = {
        "Sun": 350.0,
        "Moon": 33.0,
        "Mars": 298.0,
        "Mercury": 165.0,
        "Jupiter": 95.0,
        "Venus": 357.0,
        "Saturn": 200.0,
    }
    values = calculate_uchcha_bala(positions)
    assert values["Sun"]["angular_distance_from_exaltation"] == 20.0
    assert values["Sun"]["virupas"] == round(160.0 / 3.0, 4)


def test_uchcha_bala_rejects_missing_or_invalid_planet_longitudes():
    from core.shadbala_engine import calculate_uchcha_bala

    with pytest.raises(ValueError, match="missing planets"):
        calculate_uchcha_bala({"Sun": 10.0})
    positions = {
        "Sun": 10.0, "Moon": 33.0, "Mars": 298.0, "Mercury": 165.0,
        "Jupiter": 95.0, "Venus": 357.0, "Saturn": float("nan"),
    }
    with pytest.raises(ValueError, match="finite"):
        calculate_uchcha_bala(positions)


def test_dig_bala_is_maximum_at_traditional_directional_points():
    from core.shadbala_engine import DIG_BALA_STRONGEST_HOUSE, calculate_dig_bala

    ascendant = 15.0
    positions = {
        planet: (ascendant + (house - 1) * 30.0) % 360.0
        for planet, house in DIG_BALA_STRONGEST_HOUSE.items()
    }
    result = calculate_dig_bala(positions, ascendant)
    for planet, row in result.items():
        assert row["virupas"] == 60.0
        assert row["rupas"] == 1.0
        assert row["angular_distance_from_strongest_point"] == 0.0


def test_dig_bala_is_zero_at_opposite_directional_points():
    from core.shadbala_engine import DIG_BALA_STRONGEST_HOUSE, calculate_dig_bala

    ascendant = 15.0
    positions = {
        planet: (ascendant + (house - 1) * 30.0 + 180.0) % 360.0
        for planet, house in DIG_BALA_STRONGEST_HOUSE.items()
    }
    result = calculate_dig_bala(positions, ascendant)
    assert all(row["virupas"] == 0.0 for row in result.values())


def test_dig_bala_uses_shortest_angular_distance_and_labels_method():
    from core.shadbala_engine import calculate_dig_bala

    positions = {
        "Sun": 15.0, "Moon": 105.0, "Mars": 285.0,
        "Mercury": 15.0, "Jupiter": 15.0, "Venus": 105.0,
        "Saturn": 195.0,
    }
    result = calculate_dig_bala(positions, 15.0)
    assert result["Sun"]["angular_distance_from_strongest_point"] == 90.0
    assert result["Sun"]["virupas"] == 30.0
    assert result["Sun"]["method"] == "equal_house_ascendant_approximation"


def test_dig_bala_rejects_missing_and_invalid_inputs():
    from core.shadbala_engine import calculate_dig_bala

    with pytest.raises(ValueError, match="missing planets"):
        calculate_dig_bala({"Sun": 285.0}, 15.0)
    positions = {
        "Sun": 285.0, "Moon": 105.0, "Mars": 285.0,
        "Mercury": 15.0, "Jupiter": 15.0, "Venus": 105.0,
        "Saturn": float("nan"),
    }
    with pytest.raises(ValueError, match="finite"):
        calculate_dig_bala(positions, 15.0)
    with pytest.raises(TypeError, match="ascendant_longitude"):
        calculate_dig_bala({p: 0.0 for p in positions}, True)


def test_kendra_bala_assigns_classical_house_group_values():
    from core.shadbala_engine import calculate_kendra_bala

    ascendant = 5.0
    positions = {
        "Sun": 5.0,       # house 1: kendra
        "Moon": 35.0,     # house 2: panaphara
        "Mars": 65.0,     # house 3: apoklima
        "Mercury": 95.0,  # house 4: kendra
        "Jupiter": 125.0, # house 5: panaphara
        "Venus": 155.0,   # house 6: apoklima
        "Saturn": 185.0,  # house 7: kendra
    }
    result = calculate_kendra_bala(positions, ascendant)
    assert result["Sun"]["virupas"] == 60.0
    assert result["Moon"]["virupas"] == 30.0
    assert result["Mars"]["virupas"] == 15.0
    assert result["Mercury"]["house_category"] == "kendra"
    assert result["Jupiter"]["house_category"] == "panaphara"
    assert result["Venus"]["house_category"] == "apoklima"
    assert result["Saturn"]["rupas"] == 1.0


def test_kendra_bala_wraps_whole_sign_houses_across_zodiac_zero():
    from core.shadbala_engine import calculate_kendra_bala

    positions = {
        "Sun": 330.0, "Moon": 0.0, "Mars": 30.0, "Mercury": 60.0,
        "Jupiter": 90.0, "Venus": 120.0, "Saturn": 150.0,
    }
    result = calculate_kendra_bala(positions, 330.0)
    assert result["Sun"]["house"] == 1
    assert result["Moon"]["house"] == 2
    assert result["Mars"]["house"] == 3
    assert result["Mars"]["virupas"] == 15.0


def test_kendra_bala_rejects_missing_or_invalid_values():
    from core.shadbala_engine import calculate_kendra_bala

    with pytest.raises(ValueError, match="missing planets"):
        calculate_kendra_bala({"Sun": 10.0}, 0.0)
    positions = {
        "Sun": 10.0, "Moon": 20.0, "Mars": 30.0, "Mercury": 40.0,
        "Jupiter": 50.0, "Venus": 60.0, "Saturn": float("nan"),
    }
    with pytest.raises(ValueError, match="finite"):
        calculate_kendra_bala(positions, 0.0)
    with pytest.raises(TypeError, match="ascendant_longitude"):
        calculate_kendra_bala({p: 0.0 for p in positions}, True)



def test_partial_sthana_bala_aggregates_only_implemented_subcomponents():
    from core.shadbala_engine import (
        EXALTATION_LONGITUDES,
        calculate_partial_sthana_bala,
    )

    positions = dict(EXALTATION_LONGITUDES)
    result = calculate_partial_sthana_bala(positions, 0.0)
    assert result["status"] == "partial"
    assert result["included_subcomponents"] == [
        "uchcha_bala", "kendradi_bala", "ojhayugma_bala", "drekkana_bala"
    ]
    assert result["missing_subcomponents"] == ["saptavargaja_bala"]
    for planet, row in result["planets"].items():
        assert row["uchcha_bala_virupas"] == 60.0
        assert row["partial_sthana_bala_virupas"] == (
            row["uchcha_bala_virupas"] + row["kendradi_bala_virupas"]
            + row["ojhayugma_bala_virupas"] + row["drekkana_bala_virupas"]
        )
        assert row["complete"] is False
        assert row["missing_subcomponents"] == result["missing_subcomponents"]


def test_partial_sthana_bala_rejects_invalid_chart_inputs():
    from core.shadbala_engine import calculate_partial_sthana_bala

    with pytest.raises(ValueError, match="missing planets"):
        calculate_partial_sthana_bala({"Sun": 10.0}, 0.0)
    positions = {
        "Sun": 10.0, "Moon": 20.0, "Mars": 30.0, "Mercury": 40.0,
        "Jupiter": 50.0, "Venus": 60.0, "Saturn": float("nan"),
    }
    with pytest.raises(ValueError, match="finite"):
        calculate_partial_sthana_bala(positions, 0.0)



@pytest.mark.parametrize(
    "planet,longitude,expected_rasi,expected_navamsa,expected_total",
    [
        ("Sun", 0.0, 15.0, 15.0, 30.0),       # Aries, Aries D9
        ("Moon", 30.0, 15.0, 15.0, 30.0),     # Taurus, Taurus D9
        ("Mars", 30.0, 0.0, 0.0, 0.0),        # Mars seeks odd signs
        ("Venus", 0.0, 0.0, 0.0, 0.0),        # Venus seeks even signs
    ],
)
def test_ojhayugma_bala_checks_rasi_and_navamsa_parity(
    planet, longitude, expected_rasi, expected_navamsa, expected_total
):
    from core.shadbala_engine import (
        EXALTATION_LONGITUDES,
        calculate_ojhayugma_bala,
    )

    positions = dict(EXALTATION_LONGITUDES)
    positions[planet] = longitude
    result = calculate_ojhayugma_bala(positions)[planet]
    assert result["rasi_virupas"] == expected_rasi
    assert result["navamsa_virupas"] == expected_navamsa
    assert result["virupas"] == expected_total
    assert result["rupas"] == round(expected_total / 60.0, 4)


def test_ojhayugma_bala_derives_navamsa_across_sign_boundaries():
    from core.shadbala_engine import calculate_ojhayugma_bala, EXALTATION_LONGITUDES

    positions = dict(EXALTATION_LONGITUDES)
    positions["Sun"] = 3.3333333334
    result = calculate_ojhayugma_bala(positions)["Sun"]
    assert result["navamsa_sign_index"] == 1
    assert result["navamsa_parity"] == "even"
    assert result["navamsa_virupas"] == 0.0


def test_ojhayugma_bala_rejects_missing_or_invalid_longitudes():
    from core.shadbala_engine import calculate_ojhayugma_bala

    with pytest.raises(ValueError, match="missing planets"):
        calculate_ojhayugma_bala({"Sun": 10.0})
    positions = {
        "Sun": 10.0, "Moon": 20.0, "Mars": 30.0, "Mercury": 40.0,
        "Jupiter": 50.0, "Venus": 60.0, "Saturn": float("nan"),
    }
    with pytest.raises(ValueError, match="finite"):
        calculate_ojhayugma_bala(positions)


def test_partial_sthana_bala_includes_ojhayugma_and_marks_remaining_gaps():
    from core.shadbala_engine import (
        EXALTATION_LONGITUDES,
        calculate_partial_sthana_bala,
        calculate_ojhayugma_bala,
        calculate_kendra_bala,
        calculate_uchcha_bala,
    )

    positions = dict(EXALTATION_LONGITUDES)
    result = calculate_partial_sthana_bala(positions, 0.0)
    assert result["included_subcomponents"] == [
        "uchcha_bala", "kendradi_bala", "ojhayugma_bala", "drekkana_bala"
    ]
    assert result["missing_subcomponents"] == ["saptavargaja_bala"]
    for planet, row in result["planets"].items():
        expected = (
            calculate_uchcha_bala(positions)[planet]["virupas"]
            + calculate_kendra_bala(positions, 0.0)[planet]["virupas"]
            + calculate_ojhayugma_bala(positions)[planet]["virupas"]
            + __import__("core.drekkana_bala", fromlist=["calculate_drekkana_bala"])
              .calculate_drekkana_bala(positions)["planets"][planet]["virupas"]
        )
        assert row["partial_sthana_bala_virupas"] == round(expected, 4)
        assert row["ojhayugma_bala_virupas"] == calculate_ojhayugma_bala(positions)[planet]["virupas"]

def test_complete_sthana_bala_aggregates_all_five_subcomponents_from_classified_vargas():
    from core.shadbala_engine import calculate_sthana_bala, EXALTATION_LONGITUDES
    from core.saptavargaja_bala import VARGAS

    positions = dict(EXALTATION_LONGITUDES)
    classifications = {
        planet: {varga: "own" for varga in VARGAS}
        for planet in EXALTATION_LONGITUDES
    }
    result = calculate_sthana_bala(positions, 0.0, classifications)
    assert result["status"] == "complete_for_supplied_varga_classifications"
    assert result["included_subcomponents"] == [
        "uchcha_bala", "saptavargaja_bala", "ojhayugma_bala",
        "kendradi_bala", "drekkana_bala"
    ]
    for row in result["planets"].values():
        assert row["complete"] is True
        assert set(row["components_virupas"]) == set(result["included_subcomponents"])
        assert row["total_virupas"] == round(sum(row["components_virupas"].values()), 4)


def test_complete_sthana_bala_rejects_incomplete_varga_classifications():
    from core.shadbala_engine import calculate_sthana_bala, EXALTATION_LONGITUDES
    with pytest.raises(ValueError, match="missing vargas"):
        calculate_sthana_bala(
            dict(EXALTATION_LONGITUDES), 0.0,
            {planet: {"rasi": "own"} for planet in EXALTATION_LONGITUDES},
        )


def test_dig_bala_from_bhava_midpoints_uses_planet_specific_strongest_houses():
    from core.shadbala_engine import (
        DIG_BALA_STRONGEST_HOUSE,
        calculate_dig_bala_from_bhava_midpoints,
    )

    midpoints = {house: (house - 1) * 30.0 for house in range(1, 13)}
    positions = {
        planet: midpoints[house]
        for planet, house in DIG_BALA_STRONGEST_HOUSE.items()
    }
    result = calculate_dig_bala_from_bhava_midpoints(positions, midpoints)
    assert all(row["virupas"] == 60.0 for row in result.values())
    assert all(row["angular_distance_from_strongest_midpoint"] == 0.0
               for row in result.values())
    assert result["Sun"]["strongest_house"] == 10
    assert result["Moon"]["strongest_house"] == 4
    assert result["Mercury"]["strongest_house"] == 1
    assert result["Saturn"]["strongest_house"] == 7


def test_dig_bala_from_bhava_midpoints_is_zero_opposite_and_wraps_zero():
    from core.shadbala_engine import (
        DIG_BALA_STRONGEST_HOUSE,
        calculate_dig_bala_from_bhava_midpoints,
    )

    midpoints = {house: (house - 1) * 30.0 for house in range(1, 13)}
    positions = {
        planet: (midpoints[house] + 180.0) % 360.0
        for planet, house in DIG_BALA_STRONGEST_HOUSE.items()
    }
    result = calculate_dig_bala_from_bhava_midpoints(positions, midpoints)
    assert all(row["virupas"] == 0.0 for row in result.values())
    positions["Saturn"] = 359.0
    midpoints[7] = 1.0
    wrapped = calculate_dig_bala_from_bhava_midpoints(positions, midpoints)
    assert wrapped["Saturn"]["angular_distance_from_strongest_midpoint"] == 2.0
    assert wrapped["Saturn"]["virupas"] == round(60.0 * 178.0 / 180.0, 4)


@pytest.mark.parametrize("bad", [True, "20", float("nan"), float("inf")])
def test_dig_bala_from_bhava_midpoints_rejects_invalid_values(bad):
    from core.shadbala_engine import calculate_dig_bala_from_bhava_midpoints

    positions = {planet: 20.0 for planet in (
        "Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"
    )}
    midpoints = {house: float(house * 20) for house in range(1, 13)}
    positions["Sun"] = bad
    with pytest.raises((TypeError, ValueError)):
        calculate_dig_bala_from_bhava_midpoints(positions, midpoints)


def test_dig_bala_from_bhava_midpoints_requires_all_twelve_houses():
    from core.shadbala_engine import calculate_dig_bala_from_bhava_midpoints

    positions = {planet: 20.0 for planet in (
        "Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"
    )}
    midpoints = {house: float(house * 20) for house in range(1, 12)}
    with pytest.raises(ValueError, match="exactly house numbers"):
        calculate_dig_bala_from_bhava_midpoints(positions, midpoints)


def test_shadbala_wrapper_derives_naisargika_and_totals_six_components():
    from core.shadbala_engine import (
        COMPONENTS, MINIMUM_RUPAS, NAISARGIKA_BALA_VIRUPAS,
        calculate_shadbala_with_derived_naisargika,
    )

    chart_inputs = {
        planet: {component: 60.0 for component in COMPONENTS
                 if component != "naisargika_bala"}
        for planet in MINIMUM_RUPAS
    }
    result = calculate_shadbala_with_derived_naisargika(chart_inputs)
    for planet, row in result["planets"].items():
        assert row["components_virupas"]["naisargika_bala"] == (
            NAISARGIKA_BALA_VIRUPAS[planet]
        )
        assert row["total_virupas"] == round(
            300.0 + NAISARGIKA_BALA_VIRUPAS[planet], 4
        )
    assert result["derived_components"]["naisargika_bala"]["source"] == (
        "classical_fixed_natural_strength_table"
    )
    assert "caller-supplied" in result["method_note"]


def test_shadbala_wrapper_rejects_caller_override_of_naisargika():
    from core.shadbala_engine import (
        COMPONENTS, MINIMUM_RUPAS, calculate_shadbala_with_derived_naisargika,
    )

    chart_inputs = {
        planet: {component: 60.0 for component in COMPONENTS}
        for planet in MINIMUM_RUPAS
    }
    with pytest.raises(ValueError, match="unsupported components"):
        calculate_shadbala_with_derived_naisargika(chart_inputs)


def test_shadbala_wrapper_rejects_missing_chart_dependent_component():
    from core.shadbala_engine import (
        COMPONENTS, MINIMUM_RUPAS, calculate_shadbala_with_derived_naisargika,
    )

    chart_inputs = {
        planet: {component: 60.0 for component in COMPONENTS
                 if component not in ("naisargika_bala", "drik_bala")}
        for planet in MINIMUM_RUPAS
    }
    with pytest.raises(ValueError, match="missing components"):
        calculate_shadbala_with_derived_naisargika(chart_inputs)


def test_shadbala_wrapper_derives_dig_and_naisargika_from_chart_geometry():
    from core.shadbala_engine import (
        COMPONENTS, MINIMUM_RUPAS, DIG_BALA_STRONGEST_HOUSE,
        NAISARGIKA_BALA_VIRUPAS,
        calculate_shadbala_with_derived_dig_and_naisargika,
    )

    midpoints = {house: (house - 1) * 30.0 for house in range(1, 13)}
    positions = {
        planet: midpoints[house]
        for planet, house in DIG_BALA_STRONGEST_HOUSE.items()
    }
    inputs = {
        planet: {
            component: 60.0 for component in COMPONENTS
            if component not in ("dig_bala", "naisargika_bala")
        }
        for planet in MINIMUM_RUPAS
    }
    result = calculate_shadbala_with_derived_dig_and_naisargika(
        inputs, positions, midpoints
    )
    for planet, row in result["planets"].items():
        assert row["components_virupas"]["dig_bala"] == 60.0
        assert row["components_virupas"]["naisargika_bala"] == (
            NAISARGIKA_BALA_VIRUPAS[planet]
        )
        assert row["total_virupas"] == round(
            240.0 + 60.0 + NAISARGIKA_BALA_VIRUPAS[planet], 4
        )
    assert result["derived_components"]["dig_bala"]["source"] == (
        "supplied_bhava_midpoints"
    )


def test_shadbala_wrapper_rejects_derived_component_overrides():
    from core.shadbala_engine import (
        COMPONENTS, MINIMUM_RUPAS,
        calculate_shadbala_with_derived_dig_and_naisargika,
    )

    midpoints = {house: (house - 1) * 30.0 for house in range(1, 13)}
    positions = {planet: 0.0 for planet in MINIMUM_RUPAS}
    inputs = {
        planet: {component: 10.0 for component in COMPONENTS
                 if component != "naisargika_bala"}
        for planet in MINIMUM_RUPAS
    }
    with pytest.raises(ValueError, match="unsupported components"):
        calculate_shadbala_with_derived_dig_and_naisargika(
            inputs, positions, midpoints
        )


def test_shadbala_wrapper_requires_all_four_caller_supplied_components():
    from core.shadbala_engine import (
        COMPONENTS, MINIMUM_RUPAS,
        calculate_shadbala_with_derived_dig_and_naisargika,
    )

    midpoints = {house: (house - 1) * 30.0 for house in range(1, 13)}
    positions = {planet: 0.0 for planet in MINIMUM_RUPAS}
    inputs = {
        planet: {component: 10.0 for component in COMPONENTS
                 if component not in ("dig_bala", "naisargika_bala", "drik_bala")}
        for planet in MINIMUM_RUPAS
    }
    with pytest.raises(ValueError, match="missing components"):
        calculate_shadbala_with_derived_dig_and_naisargika(
            inputs, positions, midpoints
        )


def test_chart_strength_integration_derives_three_shadbala_components():
    from core.shadbala_engine import (
        MINIMUM_RUPAS, DIG_BALA_STRONGEST_HOUSE, COMPONENTS,
        calculate_shadbala_from_chart_strength_inputs,
    )
    from core.saptavargaja_bala import VARGAS

    ascendant = 0.0
    midpoints = {house: (house - 1) * 30.0 for house in range(1, 13)}
    positions = {
        planet: midpoints[house]
        for planet, house in DIG_BALA_STRONGEST_HOUSE.items()
    }
    classifications = {
        planet: {varga: "own" for varga in VARGAS}
        for planet in MINIMUM_RUPAS
    }
    supplied = {planet: 60.0 for planet in MINIMUM_RUPAS}
    result = calculate_shadbala_from_chart_strength_inputs(
        positions, ascendant, midpoints, classifications,
        supplied, supplied, supplied
    )
    assert result["component_names"] == COMPONENTS
    for planet, row in result["planets"].items():
        assert row["components_virupas"]["dig_bala"] == 60.0
        assert row["components_virupas"]["naisargika_bala"] > 0
        assert row["components_virupas"]["sthana_bala"] == (
            result["derived_components"]["sthana_bala"]["details"]
            ["planets"][planet]["total_virupas"]
        )
        assert row["components_virupas"]["kala_bala"] == 60.0
        assert row["components_virupas"]["cheshta_bala"] == 60.0
        assert row["components_virupas"]["drik_bala"] == 60.0


def test_chart_strength_integration_rejects_incomplete_planet_component_inputs():
    from core.shadbala_engine import (
        MINIMUM_RUPAS, DIG_BALA_STRONGEST_HOUSE,
        calculate_shadbala_from_chart_strength_inputs,
    )
    from core.saptavargaja_bala import VARGAS

    midpoints = {house: (house - 1) * 30.0 for house in range(1, 13)}
    positions = {
        planet: midpoints[house]
        for planet, house in DIG_BALA_STRONGEST_HOUSE.items()
    }
    classifications = {
        planet: {varga: "own" for varga in VARGAS}
        for planet in MINIMUM_RUPAS
    }
    supplied = {planet: 20.0 for planet in MINIMUM_RUPAS}
    del supplied["Saturn"]
    with pytest.raises(ValueError, match="missing planets"):
        calculate_shadbala_from_chart_strength_inputs(
            positions, 0.0, midpoints, classifications,
            supplied, {p: 20.0 for p in MINIMUM_RUPAS},
            {p: 20.0 for p in MINIMUM_RUPAS}
        )


def test_shadbala_chart_integration_aggregates_eight_kala_factors():
    from core.shadbala_engine import (
        MINIMUM_RUPAS, DIG_BALA_STRONGEST_HOUSE,
        calculate_shadbala_with_kala_factors,
    )
    from core.saptavargaja_bala import VARGAS
    from core.kala_bala_ledger import FACTORS

    midpoints = {house: (house - 1) * 30.0 for house in range(1, 13)}
    positions = {
        planet: midpoints[house]
        for planet, house in DIG_BALA_STRONGEST_HOUSE.items()
    }
    classifications = {
        planet: {varga: "own" for varga in VARGAS}
        for planet in MINIMUM_RUPAS
    }
    kala_factors = {
        planet: {factor: 5.0 for factor in FACTORS}
        for planet in MINIMUM_RUPAS
    }
    supplied = {planet: 12.0 for planet in MINIMUM_RUPAS}
    result = calculate_shadbala_with_kala_factors(
        positions, 0.0, midpoints, classifications, kala_factors,
        supplied, supplied, kala_convention="test-classical-convention"
    )
    assert result["derived_components"]["kala_bala"]["source"] == (
        "eight_factor_kala_bala_ledger"
    )
    for planet, row in result["planets"].items():
        assert row["components_virupas"]["kala_bala"] == 40.0
        assert (
            result["derived_components"]["kala_bala"]["details"]
            ["planets"][planet]["total_virupas"] == 40.0
        )


def test_shadbala_chart_integration_requires_all_eight_kala_factors():
    from core.shadbala_engine import (
        MINIMUM_RUPAS, DIG_BALA_STRONGEST_HOUSE,
        calculate_shadbala_with_kala_factors,
    )
    from core.saptavargaja_bala import VARGAS
    from core.kala_bala_ledger import FACTORS

    midpoints = {house: (house - 1) * 30.0 for house in range(1, 13)}
    positions = {
        planet: midpoints[house]
        for planet, house in DIG_BALA_STRONGEST_HOUSE.items()
    }
    classifications = {
        planet: {varga: "own" for varga in VARGAS}
        for planet in MINIMUM_RUPAS
    }
    kala_factors = {
        planet: {factor: 5.0 for factor in FACTORS if factor != "hora_bala"}
        for planet in MINIMUM_RUPAS
    }
    supplied = {planet: 12.0 for planet in MINIMUM_RUPAS}
    with pytest.raises(ValueError, match="eight Kala Bala factors"):
        calculate_shadbala_with_kala_factors(
            positions, 0.0, midpoints, classifications, kala_factors,
            supplied, supplied, kala_convention="test"
        )
