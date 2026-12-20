import pytest

from core.android_text_renderer import validate_bitmap_dimensions


def test_bitmap_dimension_guard_accepts_reasonable_page():
    assert validate_bitmap_dimensions(1440, 3000) == (1440, 3000)


@pytest.mark.parametrize("dimensions", [(0, 10), (10, 0), (-1, 4)])
def test_bitmap_dimension_guard_rejects_non_positive_dimensions(dimensions):
    with pytest.raises(ValueError):
        validate_bitmap_dimensions(*dimensions)


def test_bitmap_dimension_guard_rejects_excessive_dimension_and_pixel_budget():
    with pytest.raises(ValueError, match="maximum dimension"):
        validate_bitmap_dimensions(1440, 12001)
    with pytest.raises(ValueError, match="pixel budget"):
        validate_bitmap_dimensions(5000, 5000)


def test_bitmap_dimension_guard_rejects_boolean_dimensions():
    with pytest.raises(TypeError):
        validate_bitmap_dimensions(True, 100)
