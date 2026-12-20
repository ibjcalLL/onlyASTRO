from datetime import date

import pytest

from core.jaimini_engine import argala_from_sign, chara_dasha_sequence


POSITIONS = {
    "Sun": 12.0, "Moon": 42.0, "Mars": 72.0, "Mercury": 102.0,
    "Jupiter": 132.0, "Venus": 162.0, "Saturn": 192.0,
}


def test_chara_dasha_can_be_anchored_to_a_birth_calendar_date():
    result = chara_dasha_sequence(
        0.0, POSITIONS, count=4, start_date="2000-01-01"
    )
    assert result["calendar_anchor"] == "2000-01-01"
    assert result["year_length_days"] == 365.2425
    periods = result["periods"]
    assert periods[0]["start_date"] == "2000-01-01"
    for previous, following in zip(periods, periods[1:]):
        assert previous["end_date"] == following["start_date"]
    assert periods[-1]["end_date"] > periods[-1]["start_date"]


def test_chara_dasha_accepts_date_object_and_keeps_unanchored_default():
    anchored = chara_dasha_sequence(0.0, POSITIONS, count=1, start_date=date(2000, 1, 1))
    unanchored = chara_dasha_sequence(0.0, POSITIONS, count=1)
    assert anchored["periods"][0]["start_date"] == "2000-01-01"
    assert "start_date" not in unanchored["periods"][0]
    assert unanchored["calendar_anchor"] is None


@pytest.mark.parametrize("bad", ["01-01-2000", "not-a-date"])
def test_chara_dasha_rejects_invalid_calendar_anchor(bad):
    with pytest.raises(ValueError, match="ISO calendar date"):
        chara_dasha_sequence(0.0, POSITIONS, start_date=bad)


def test_argala_rejects_coerced_or_out_of_range_target_signs():
    for bad in (True, "1", -1, 12):
        with pytest.raises((TypeError, ValueError)):
            argala_from_sign(POSITIONS, bad)
    with pytest.raises(TypeError, match="positions"):
        argala_from_sign([], 0)
