"""Regression corpus for Bengali and Devanagari orthographic sequences."""
import unittest

from core.bengali_allographs import analyse_bengali_sequences
from core.devanagari_allographs import analyse_devanagari_sequences
from core.indic_alignment import grapheme_clusters


class IndicEdgeCaseTests(unittest.TestCase):
    def test_bengali_multiple_sequences_keep_source_offsets(self):
        text = "র্ক ক্র ক্য"
        items = analyse_bengali_sequences(text)
        self.assertEqual([x.kind for x in items], ["reph", "ra_phala", "ya_phala"])
        for item in items:
            self.assertEqual(text[item.start:item.end], item.text)

    def test_bengali_malformed_or_incomplete_sequences_are_not_invented(self):
        for sample in ("র্", "ক্", "অ্র", "র্A"):
            self.assertEqual(analyse_bengali_sequences(sample), ())

    def test_devanagari_multiple_sequences_keep_source_offsets(self):
        text = "र्क क्र"
        items = analyse_devanagari_sequences(text)
        self.assertEqual([x.kind for x in items], ["reph", "rakar"])
        for item in items:
            self.assertEqual(text[item.start:item.end], item.text)

    def test_devanagari_incomplete_sequences_are_not_invented(self):
        for sample in ("र्", "क्", "र्A"):
            self.assertEqual(analyse_devanagari_sequences(sample), ())

    def test_joiner_and_marks_are_preserved_without_reordering(self):
        for sample in ("क्\u200dषि", "ক্\u200dষি", "हिंदी", "বাংলাঁ"):
            clusters = grapheme_clusters(sample)
            self.assertEqual("".join(c.text for c in clusters), sample)
            self.assertEqual(clusters[0].start, 0)
            self.assertEqual(clusters[-1].end, len(sample))


if __name__ == "__main__":
    unittest.main()
