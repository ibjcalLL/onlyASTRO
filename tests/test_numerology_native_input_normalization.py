import pytest

from core.native_numerology import hebrew_gematria, greek_isopsephy, katapayadi_value


def test_hebrew_niqqud_and_punctuation_are_ignored():
    assert hebrew_gematria("שָׁלוֹם!")["total"] == hebrew_gematria("שלום")["total"]


def test_greek_combining_diacritics_are_normalized():
    assert greek_isopsephy("ά")["total"] == greek_isopsephy("α")["total"]


def test_katapayadi_vowels_and_punctuation_do_not_add_digits():
    plain = katapayadi_value("कखग", "devanagari")
    decorated = katapayadi_value("अ-क्?ख़ग", "devanagari")
    assert decorated["encoded_number"] == plain["encoded_number"]


def test_native_calculators_reject_non_text_input():
    for call in (lambda: hebrew_gematria(None), lambda: greek_isopsephy(7),
                 lambda: katapayadi_value(None, "bengali")):
        with pytest.raises(TypeError):
            call()
