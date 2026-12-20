import pytest

from core.drik_aspect_filter import filter_graha_drishti_aspects


def positions():
    return {"Sun": 0, "Moon": 180, "Mars": 45, "Mercury": 80,
            "Jupiter": 120, "Venus": 200, "Saturn": 300}


def test_orb_filter_keeps_exact_aspects_and_reports_policy():
    result = filter_graha_drishti_aspects(positions(), maximum_orb_degrees=0)
    assert result["maximum_orb_degrees"] == 0.0
    assert result["aspect_count"] > 0
    assert all(row["angular_deviation_degrees"] == 0 for row in result["aspects"])
    assert result["formula_implemented"] is False


def test_wider_orb_cannot_remove_aspects():
    narrow = filter_graha_drishti_aspects(positions(), maximum_orb_degrees=2)
    wide = filter_graha_drishti_aspects(positions(), maximum_orb_degrees=8)
    assert wide["aspect_count"] >= narrow["aspect_count"]


@pytest.mark.parametrize("orb", [-0.1, 180.1, float("nan"), float("inf"), True])
def test_invalid_orb_is_rejected(orb):
    with pytest.raises((TypeError, ValueError)):
        filter_graha_drishti_aspects(positions(), maximum_orb_degrees=orb)
