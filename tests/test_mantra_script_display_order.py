"""Ensure mantra cards display the four requested script forms exactly once."""
import unittest
from pathlib import Path


class MantraScriptDisplayOrderTests(unittest.TestCase):
    def test_mantra_card_uses_the_three_requested_presentations_in_order(self):
        source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
        start = source.index('                for label, key, font in (', source.index('if is_mantra:'))
        end = source.index('                ):', start)
        block = source[start:end]
        expected = (
            '("SANSKRIT (DEVANAGARI)", "sanskrit", "JyotiSanskrit")',
            '("বাংলা (BENGALI)", "bengali", "JyotiBengali")',
            '("ENGLISH ROMAN TRANSLITERATION", "roman", "JyotiLatin")',
        )
        positions = [block.index(item) for item in expected]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(block.count('"sanskrit"'), 1)
        self.assertEqual(block.count('"bengali"'), 1)
        self.assertEqual(block.count('"roman"'), 1)
        self.assertNotIn('"hindi"', block)


if __name__ == "__main__":
    unittest.main()
