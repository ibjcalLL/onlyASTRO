"""Tests for the comparative mantra classification reference."""
import unittest

from core.remedy_catalog import EXHAUSTIVE_MANTRA_TYPES


class ExhaustiveMantraTypesTests(unittest.TestCase):
    def test_all_three_categories_have_all_four_purposes(self):
        categories = {
            "Vaidika (Vedic) Mantras",
            "Tāntrika Mantras",
            "Paurāṇika Mantras",
        }
        purposes = {
            "Mokṣa / Ādhyātmika Mantras",
            "Śāntika & Pauṣṭika Mantras",
            "Kāmya Mantras",
            "Ṣaṭkarma Mantras",
        }
        self.assertEqual(len(EXHAUSTIVE_MANTRA_TYPES), 12)
        self.assertEqual(
            {(row["category"], row["purpose"]) for row in EXHAUSTIVE_MANTRA_TYPES},
            {(category, purpose) for category in categories for purpose in purposes},
        )

    def test_every_table_row_has_explanatory_procedure(self):
        for row in EXHAUSTIVE_MANTRA_TYPES:
            with self.subTest(category=row["category"], purpose=row["purpose"]):
                self.assertTrue(row["scope"].strip())
                self.assertTrue(row["procedure"].strip())

    def test_non_tantric_satkarma_rows_explain_the_classification_limit(self):
        for row in EXHAUSTIVE_MANTRA_TYPES:
            if row["purpose"] == "Ṣaṭkarma Mantras" and row["category"] != "Tāntrika Mantras":
                self.assertIn("not", row["scope"].lower())


if __name__ == "__main__":
    unittest.main()
