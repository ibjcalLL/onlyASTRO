import pytest
from core.signed_drik_aggregation import aggregate_signed_drik_aspects
from core.drik_bala_contract import PLANETS


def classifications():
    return {p: "neutral" for p in PLANETS} | {"Mars":"malefic", "Jupiter":"benefic"}


def test_signed_contributions_can_be_positive_and_negative():
    weighted = {"strength_curve":"linear_declared_policy","aspects":[
        {"aspecting_planet":"Mars","aspected_planet":"Moon","strength_fraction":0.75},
        {"aspecting_planet":"Jupiter","aspected_planet":"Moon","strength_fraction":0.5},
    ]}
    result = aggregate_signed_drik_aspects(weighted, influence_classification=classifications())
    moon = result["planets"]["Moon"]
    assert moon["drik_bala_virupas"] == -15.0
    assert [x["signed_virupas"] for x in moon["contributions"]] == [-45.0, 30.0]


def test_missing_classification_and_invalid_strength_rejected():
    with pytest.raises(ValueError):
        aggregate_signed_drik_aspects({"aspects":[]}, influence_classification={"Sun":"benefic"})
    with pytest.raises(ValueError):
        aggregate_signed_drik_aspects({"aspects":[{"aspecting_planet":"Mars","aspected_planet":"Moon","strength_fraction":1.2}]}, influence_classification=classifications())


def test_neutral_contributes_zero():
    weighted = {"aspects":[{"aspecting_planet":"Sun","aspected_planet":"Saturn","strength_fraction":1.0}]}
    result = aggregate_signed_drik_aspects(weighted, influence_classification=classifications())
    assert result["planets"]["Saturn"]["drik_bala_virupas"] == 0.0
