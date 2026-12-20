import pytest

from core.palmistry_engine import analyze_hand_observations


@pytest.mark.parametrize("key,value", [
    ("palm_length_width_ratio", 0),
    ("palm_length_width_ratio", 3),
    ("middle_finger_palm_ratio", 1.25),
    ("index_ring_ratio", 0.9),
    ("thumb_length_palm_ratio", 0.5),
    ("finger_spread_degrees", 180),
])
def test_morphology_measurements_accept_documented_boundaries(key, value):
    result = analyze_hand_observations({key: value})
    assert result["morphology"][key] == float(value)


@pytest.mark.parametrize("key,value", [
    ("palm_length_width_ratio", -0.1),
    ("palm_length_width_ratio", 3.1),
    ("finger_spread_degrees", 180.1),
    ("middle_finger_palm_ratio", float("nan")),
    ("index_ring_ratio", float("inf")),
])
def test_invalid_morphology_measurements_are_rejected(key, value):
    with pytest.raises(ValueError):
        analyze_hand_observations({key: value})
