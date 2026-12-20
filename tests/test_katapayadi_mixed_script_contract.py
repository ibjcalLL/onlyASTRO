import pytest

from core.native_numerology import katapayadi_value


@pytest.mark.parametrize("text,script", [
    ("কখग", "bengali"),
    ("कखগ", "devanagari"),
])
def test_katapayadi_rejects_mixed_bengali_and_devanagari_input(text, script):
    with pytest.raises(ValueError, match="different Indic script"):
        katapayadi_value(text, script)


def test_katapayadi_accepts_own_script_with_spaces_and_punctuation():
    assert katapayadi_value("ক-খ গ", "bengali")["encoded_number"] == 321
