import pytest
from core.horoscope_convention_profile import get_convention_profile, ensure_same_convention

def test_profiles_are_explicit():
    assert get_convention_profile("north_indian")["score_system"] == "ashtakoota_36"
    assert get_convention_profile("south_indian")["porutham"] is True

def test_unknown_profile_rejected():
    with pytest.raises(ValueError):
        get_convention_profile("made_up")

def test_mixed_conventions_rejected():
    assert ensure_same_convention({"convention": "north_indian"}, {"convention": "kerala"})["compatible"] is False

def test_missing_convention_is_not_assumed():
    assert ensure_same_convention({}, {})["status"] == "convention_not_selected"
