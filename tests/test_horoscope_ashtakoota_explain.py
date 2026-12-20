import pytest
from core.horoscope_ashtakoota_explain import explain_ashtakoota

def test_partial_scores_do_not_claim_full_36():
    result = explain_ashtakoota({"varna": 1, "vashya": 2})
    assert result["earned_points"] == 3
    assert result["assessed_maximum"] == 3
    assert result["full_score_maximum"] == 36
    assert result["complete"] is False

def test_complete_score_is_bounded_by_36():
    result = explain_ashtakoota(dict(varna=1, vashya=2, tara=3, yoni=4, maitri=5, gana=6, bhakoot=7, nadi=8))
    assert result["earned_points"] == 36 and result["complete"]

def test_out_of_range_rejected():
    with pytest.raises(ValueError):
        explain_ashtakoota({"nadi": 9})

def test_unknown_component_rejected():
    with pytest.raises(ValueError):
        explain_ashtakoota({"bonus": 2})
