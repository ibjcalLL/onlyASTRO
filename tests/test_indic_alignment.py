"""Unicode alignment-analysis tests for Bengali and Devanagari."""
import unittest

from core.indic_alignment import (
    alignment_report,
    analyse_codepoints,
    grapheme_clusters,
)


class IndicAlignmentTests(unittest.TestCase):
    def test_bengali_virama_conjunct_stays_in_one_cluster(self):
        clusters = grapheme_clusters("ক্ষ")
        self.assertEqual(len(clusters), 1)
        self.assertEqual(clusters[0].script, "Bengali")
        self.assertIn("virama", [item.role for item in clusters[0].codepoints])

    def test_devanagari_virama_conjunct_stays_in_one_cluster(self):
        clusters = grapheme_clusters("क्ष")
        self.assertEqual(len(clusters), 1)
        self.assertEqual(clusters[0].script, "Devanagari")

    def test_bengali_and_devanagari_prebase_vowels_are_classified(self):
        bengali = analyse_codepoints("কি")
        devanagari = analyse_codepoints("कि")
        self.assertIn("prebase_or_split_vowel_sign", [item.role for item in bengali])
        self.assertIn("prebase_vowel_sign", [item.role for item in devanagari])

    def test_spacing_vowel_signs_are_classified_separately(self):
        bengali = analyse_codepoints("কা")
        devanagari = analyse_codepoints("का")
        self.assertIn("spacing_vowel_sign", [item.role for item in bengali])
        self.assertIn("spacing_vowel_sign", [item.role for item in devanagari])

    def test_marks_and_joiners_remain_attached(self):
        for sample in ("ক্\u200dষ", "क्\u200dष", "কাঁ", "हिंदी"):
            clusters = grapheme_clusters(sample)
            self.assertEqual("".join(item.text for item in clusters), sample)
            self.assertTrue(clusters)

    def test_alignment_report_preserves_normalized_text_and_offsets(self):
        result = alignment_report("ক্ষ कि")
        self.assertEqual(result["normalized_text"], "ক্ষ कि")
        self.assertEqual(result["clusters"][0]["text"], "ক্ষ")
        self.assertEqual(result["clusters"][0]["start"], 0)

    def test_empty_input_is_empty(self):
        self.assertEqual(grapheme_clusters(""), tuple())
        self.assertEqual(alignment_report("")["cluster_count"], 0)


if __name__ == "__main__":
    unittest.main()
