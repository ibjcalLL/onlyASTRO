import pytest

from core.palmistry_engine import analyze_hand_observations


@pytest.mark.parametrize("key,value", [
    ("palm_length_width_ratio", 1.4),
    ("middle_finger_palm_ratio", "1.2"),
    ("index_ring_ratio", 0.95),
    ("thumb_length_palm_ratio", 0.7),
    ("finger_spread_degrees", 45),
])
def test_valid_numeric_measurements_are_returned_as_floats(key, value):
    result = analyze_hand_observations({key: value})
    assert result["morphology"][key] == float(value)


@pytest.mark.parametrize("key", [
    "palm_length_width_ratio", "middle_finger_palm_ratio", "index_ring_ratio",
    "thumb_length_palm_ratio", "finger_spread_degrees",
])
def test_boolean_is_not_accepted_as_a_numeric_measurement(key):
    with pytest.raises(ValueError, match="numeric"):
        analyze_hand_observations({key: True})
