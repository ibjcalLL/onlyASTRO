from core.android_text_renderer import split_markup_pages


def test_split_markup_pages_keeps_pages_within_budget_for_long_unbroken_lines():
    pages = split_markup_pages("A" * 31, max_chars=10)
    assert pages == ["A" * 10, "A" * 10, "A" * 10, "A"]


def test_split_markup_pages_preserves_paragraph_content_and_order():
    pages = split_markup_pages("first paragraph\nsecond paragraph", max_chars=12)
    assert "\n".join(pages) == "first\nparagrap\nh\nsecond\nparagraph"


def test_split_markup_pages_rejects_invalid_budget():
    import pytest
    for value in (0, -1, True, 1.5):
        with pytest.raises(ValueError):
            split_markup_pages("text", max_chars=value)
