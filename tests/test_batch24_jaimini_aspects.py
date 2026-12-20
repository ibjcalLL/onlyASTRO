import pytest
from core.jaimini_engine import sign_aspects


def test_movable_sign_excludes_adjacent_fixed_signs():
    assert sign_aspects(0) == (4, 7, 10)


def test_dual_signs_aspect_other_dual_signs():
    assert sign_aspects(2) == (5, 8, 11)


def test_sign_aspects_rejects_boolean_index():
    with pytest.raises(TypeError):
        sign_aspects(True)
