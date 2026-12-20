import pytest
from core.drik_aspect_strength import score_graha_drishti_aspects


def geometry():
    return {"aspects": [
        {"aspecting_planet":"Mars","aspected_planet":"Moon","angular_deviation_degrees":0},
        {"aspecting_planet":"Jupiter","aspected_planet":"Sun","angular_deviation_degrees":5},
        {"aspecting_planet":"Saturn","aspected_planet":"Venus","angular_deviation_degrees":10},
    ]}


def test_linear_curve_has_full_half_and_zero_strength():
    result = score_graha_drishti_aspects(geometry(), maximum_orb_degrees=10)
    strengths = [row["strength_fraction"] for row in result["aspects"]]
    assert strengths == [1.0, 0.5, 0.0]


def test_outside_orb_is_excluded():
    result = score_graha_drishti_aspects(geometry(), maximum_orb_degrees=5)
    assert len(result["aspects"]) == 2


@pytest.mark.parametrize("orb", [0, -1, 180.1, float("nan"), True])
def test_invalid_orb_rejected(orb):
    with pytest.raises((TypeError, ValueError)):
        score_graha_drishti_aspects(geometry(), maximum_orb_degrees=orb)


def test_unsupported_curve_rejected():
    with pytest.raises(ValueError):
        score_graha_drishti_aspects(geometry(), maximum_orb_degrees=8, curve="traditional")
