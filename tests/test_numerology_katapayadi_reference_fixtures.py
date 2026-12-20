import pytest

from core.native_numerology import katapayadi_value


@pytest.mark.parametrize("script,word", [
    ("bengali", "কখগ"),
    ("devanagari", "कखग"),
])
def test_katapayadi_reads_consonant_digits_right_to_left(script, word):
    result = katapayadi_value(word, script)
    assert result["digits_in_reading_order"] == [1, 2, 3]
    assert result["encoded_number"] == 321


@pytest.mark.parametrize("script,word", [
    ("bengali", "কখগঘঙচছজঝঞ"),
    ("devanagari", "कखगघङचछजझञ"),
])
def test_katapayadi_zero_and_nine_consonant_values(script, word):
    result = katapayadi_value(word, script)
    assert result["digits_in_reading_order"] == [1, 2, 3, 4, 5, 6, 7, 8, 9, 0]
    assert result["encoded_number"] == 9876543210


def test_katapayadi_rejects_mixed_indic_scripts():
    with pytest.raises(ValueError):
        katapayadi_value("কख", "bengali")
