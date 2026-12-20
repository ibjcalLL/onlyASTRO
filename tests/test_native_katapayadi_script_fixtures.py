import pytest

from core.native_numerology import katapayadi_value


@pytest.mark.parametrize("text,script,expected", [
    ("কখগঘঙ", "bengali", 54321),
    ("कखगघङ", "devanagari", 54321),
    ("কখগ", "bengali", 321),
    ("कखग", "devanagari", 321),
])
def test_katapayadi_consonants_are_encoded_right_to_left(text, script, expected):
    result = katapayadi_value(text, script)
    assert result["encoded_number"] == expected


def test_unsupported_script_name_is_rejected():
    with pytest.raises(ValueError):
        katapayadi_value("কখগ", "latin")
