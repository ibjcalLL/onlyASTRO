from core.jaimini_engine import chara_dasha_sequence


def test_chara_dasha_dates_are_monotonic_from_explicit_anchor():
    result = chara_dasha_sequence(10.0, {}, count=3, start_date="2000-01-01")
    periods = result["periods"]
    assert periods[0]["start_date"] == "2000-01-01"
    assert periods[0]["end_date"] == periods[1]["start_date"]
    assert periods[1]["end_date"] == periods[2]["start_date"]
    assert result["calendar_anchor"] == "2000-01-01"


def test_chara_dasha_rejects_invalid_anchor():
    import pytest
    with pytest.raises(ValueError): chara_dasha_sequence(10.0, {}, start_date="2000-02-30")
