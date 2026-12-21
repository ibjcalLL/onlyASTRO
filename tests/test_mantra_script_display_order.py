"""Mantra cards must show exactly Sanskrit, Bengali script and Roman forms."""
from pathlib import Path


def test_mantra_card_uses_exactly_three_presentations_in_required_order():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    start = source.index('for label, value, key, font in (', source.index('if is_mantra:'))
    end = source.index('):', start)
    block = source[start:end]
    expected = (
        '("SANSKRIT (DEVANAGARI)", entry["sanskrit"], "sanskrit", "JyotiSanskrit")',
        '("বাংলা (BENGALI SCRIPT TRANSCRIPTION)", mantra_bengali, "bengali", "JyotiBengali")',
        '("ENGLISH ROMAN TRANSLITERATION", entry["roman"], "roman", "JyotiLatin")',
    )
    positions = [block.index(item) for item in expected]
    assert positions == sorted(positions)
    assert block.count('("') == 3
    assert "हिन्दी" not in block
    assert 'transcribe_sanskrit_to_bengali(entry["sanskrit"])' in source
    assert "entry[key]" not in source
