"""Sanskrit mantra script transcription tests; no semantic translation."""
import pytest

from core.mantra_transliteration import transcribe_sanskrit_to_bengali


def test_bengali_transcription_preserves_mantra_words_and_meaning():
    assert transcribe_sanskrit_to_bengali("ॐ नमः शिवाय ॥") == "ওঁ নমঃ শিবায় ॥"


def test_bengali_transcription_preserves_spacing_and_digits():
    assert transcribe_sanskrit_to_bengali("ॐ १०८") == "ওঁ ১০৮"


def test_empty_input_is_safe():
    assert transcribe_sanskrit_to_bengali("") == ""


def test_transcription_does_not_translate_ordinary_source_words():
    source = "सर्वे भवन्तु सुखिनः"
    result = transcribe_sanskrit_to_bengali(source)
    assert "সর্বে" in result
    assert "সকলেই" not in result
