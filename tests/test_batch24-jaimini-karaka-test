import pytest
from core.jaimini_engine import chara_karakas


def test_eight_karaka_mode_returns_all_roles_in_rank_order():
    positions = {name: index * 40.0 + 1.0 for index, name in enumerate(("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu"))}
    result = chara_karakas(positions, include_rahu=True)
    assert len(result) == 8
    assert result[0]["karaka"] == "Atmakaraka"
    assert result[-1]["karaka"] == "PitruKaraka"


def test_chara_karakas_requires_complete_input():
    with pytest.raises(ValueError):
        chara_karakas({"Sun": 10.0})
