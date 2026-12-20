import pytest
from core.kp_engine import _division_lords


def test_kp_division_lords_wraps_longitude_and_preserves_nakshatra():
    zero = _division_lords(0.0, depth=3)
    wrapped = _division_lords(360.0, depth=3)
    assert zero == wrapped
    assert zero["nakshatra"] == "Ashwini"
    assert {"nakshatra_lord", "sub_lord", "sub_sub_lord"} <= set(zero)


@pytest.mark.parametrize("depth", [0, 4, True, 1.5, "2"])
def test_kp_division_lords_rejects_invalid_depth(depth):
    with pytest.raises(ValueError):
        _division_lords(12.0, depth=depth)


def test_kp_division_lords_rejects_nonfinite_longitude():
    with pytest.raises(ValueError):
        _division_lords(float("nan"))
