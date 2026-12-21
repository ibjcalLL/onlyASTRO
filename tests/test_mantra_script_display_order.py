"""Ensure mantra cards show Sanskrit, Bengali/Hindi script forms and Roman text."""
import unittest
from pathlib import Path

class MantraScriptDisplayOrderTests(unittest.TestCase):
    def test_mantra_card_uses_all_four_presentations_in_order(self):
        source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
        start = source.index('for label, value, key, font in (', source.index('if is_mantra:'))
        end = source.index('):', start)
        block = source[start:end]
        expected = (
            '("SANSKRIT (DEVANAGARI)", entry["sanskrit"], "sanskrit", "JyotiSanskrit")',
            '("বাংলা (BENGALI SCRIPT TRANSCRIPTION)", mantra_bengali, "bengali", "JyotiBengali")',
            '("हिन्दी (DEVANAGARI TRANSCRIPTION)", mantra_hindi, "hindi_script", "JyotiDevanagari")',
            '("ENGLISH ROMAN TRANSLITERATION", entry["roman"], "roman", "JyotiLatin")',
        )
        positions = [block.index(item) for item in expected]
        self.assertEqual(positions, sorted(positions))
        self.assertIn('transcribe_sanskrit(entry["sanskrit"], "bn")', source)
        self.assertIn('transcribe_sanskrit(entry["sanskrit"], "hi")', source)

if __name__ == "__main__":
    unittest.main()
