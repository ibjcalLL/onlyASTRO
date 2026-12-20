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
