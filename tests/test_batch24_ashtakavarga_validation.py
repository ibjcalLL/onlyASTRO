import pytest
from core.ashtakavarga_tajika_audit import validate_sign_values, validate_tajika_year, validate_tajika_longitude


def test_sign_values_requires_twelve_bounded_integers():
    assert len(validate_sign_values([0] * 12)) == 12
    with pytest.raises(ValueError):
        validate_sign_values([9] + [0] * 11)


def test_tajika_year_bounds_and_boolean_rejection():
    assert validate_tajika_year(1900) == 1900
    assert validate_tajika_year(9990) == 9990
    with pytest.raises(ValueError):
        validate_tajika_year(True)


def test_tajika_longitude_normalizes_full_turns():
    assert validate_tajika_longitude(361.5) == pytest.approx(1.5)
