import pytest
from core.native_numerology import hebrew_gematria, greek_isopsephy, katapayadi_value


def test_native_numerology_rejects_empty_or_wrong_script_input():
    with pytest.raises(ValueError): hebrew_gematria("123")
    with pytest.raises(ValueError): greek_isopsephy("123")
    with pytest.raises(ValueError): katapayadi_value("বাংলা", "latin")


def test_native_numerology_rejects_non_text_and_oversized_input():
    with pytest.raises(TypeError): hebrew_gematria(123)
    with pytest.raises(ValueError): greek_isopsephy("α" * 257)
