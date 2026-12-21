import pytest

from core.cheshta_bala_formula import (
    PLANETS, calculate_cheshta_bala, calculate_chart_cheshta_bala,
)
from core.shadbala_cheshta_adapter import calculate_shadbala_with_derived_cheshta
from core.shadbala_engine import COMPONENTS


def test_mars_formula_matches_hand_calculated_reference_vector():
    result = calculate_cheshta_bala(
        "Mars", mean_longitude=10.0, true_longitude=20.0,
        shighrocca_longitude=100.0,
    )
    assert result["mean_true_midpoint_degrees"] == 15.0
    assert result["cheshta_kendra_degrees"] == 85.0
    assert result["virupas"] == pytest.approx(85.0 / 3.0)


def test_wraparound_uses_shortest_angular_distance():
    result = calculate_cheshta_bala(
        "Saturn", mean_longitude=350.0, true_longitude=10.0,
        shighrocca_longitude=20.0,
    )
    assert result["mean_true_midpoint_degrees"] == 0.0
    assert result["cheshta_kendra_degrees"] == 20.0
    assert result["virupas"] == pytest.approx(20.0 / 3.0)


def test_opposition_is_sixty_virupas():
    result = calculate_cheshta_bala(
        "Jupiter", mean_longitude=0.0, true_longitude=0.0,
        shighrocca_longitude=180.0,
    )
    assert result["virupas"] == 60.0


def test_sun_and_moon_use_bphs_special_rules():
    assert calculate_cheshta_bala("Sun", ayana_bala=42)["virupas"] == 42.0
    assert calculate_cheshta_bala("Moon", paksha_bala=27)["virupas"] == 27.0
    with pytest.raises(ValueError, match="Ayana Bala"):
        calculate_cheshta_bala("Sun")
    with pytest.raises(ValueError, match="Paksha Bala"):
        calculate_cheshta_bala("Moon")


def test_chart_requires_all_seven_planets_and_motion_provenance():
    inputs = {
        "Sun": {"ayana_bala": 40}, "Moon": {"paksha_bala": 30},
        **{p: {"mean_longitude": 10, "true_longitude": 20,
               "shighrocca_longitude": 100}
           for p in ("Mars", "Mercury", "Jupiter", "Venus", "Saturn")},
    }
    result = calculate_chart_cheshta_bala(
        inputs, motion_source_reference="independent-ephemeris-fixture-set"
    )
    assert set(result["planets"]) == set(PLANETS)
    assert result["formula_implemented"] is True
    assert result["independent_fixture_validation"] == "pending_external_fixture_review"


def test_shadbala_integration_derives_cheshta_only():
    other = {
        p: {name: 10.0 for name in COMPONENTS if name != "cheshta_bala"}
        for p in PLANETS
    }
    inputs = {
        "Sun": {"ayana_bala": 40}, "Moon": {"paksha_bala": 30},
        **{p: {"mean_longitude": 10, "true_longitude": 20,
               "shighrocca_longitude": 100}
           for p in ("Mars", "Mercury", "Jupiter", "Venus", "Saturn")},
    }
    result = calculate_shadbala_with_derived_cheshta(
        other, inputs, convention="BPHS Chapter 27, verses 18 and 24-25",
        source_reference="https://www.siva.sh/brihat-parashara-hora-shastra/27/21-25",
        motion_source_reference="independent-ephemeris-fixture-set",
    )
    assert result["planets"]["Mars"]["components_virupas"]["cheshta_bala"] == pytest.approx(85 / 3)
    assert result["derived_components"]["cheshta_bala"]["formula_implemented"] is True
