from core.jaimini_engine import sign_aspects, MOVABLE, FIXED, DUAL


def test_all_movable_signs_aspect_three_non_adjacent_fixed_signs():
    for source in MOVABLE:
        targets = set(sign_aspects(source))
        assert len(targets) == 3
        assert targets <= FIXED
        assert (source + 1) % 12 not in targets
        assert (source - 1) % 12 not in targets


def test_all_dual_signs_aspect_other_three_dual_signs():
    for source in DUAL:
        targets = set(sign_aspects(source))
        assert len(targets) == 3
        assert targets == DUAL - {source}
