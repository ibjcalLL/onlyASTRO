"""Sanskrit mantra script transcription tests for Bengali and Hindi."""
import pytest
from core.mantra_transliteration import transcribe_sanskrit

def test_hindi_transcription_preserves_devanagari_source():
    source = "ॐ नमः शिवाय"
    assert transcribe_sanskrit(source, "hi") == source

def test_bengali_transcription_converts_letters_vowel_marks_and_sanskrit_signs():
    assert transcribe_sanskrit("ॐ नमः शिवाय ॥", "bn") == "ওঁ নমঃ শিবায় ॥"

def test_bengali_transcription_preserves_spacing_and_digits():
    assert transcribe_sanskrit("ॐ १०८", "bn") == "ওঁ ১০৮"

def test_empty_input_is_safe():
    assert transcribe_sanskrit("", "bn") == ""

def test_unsupported_language_is_rejected():
    with pytest.raises(ValueError, match="target_language"):
        transcribe_sanskrit("ॐ", "ta")
