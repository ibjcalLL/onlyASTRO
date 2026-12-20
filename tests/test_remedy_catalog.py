"""Tests for the comparative mantra classification reference."""
import unittest

from core.remedy_catalog import EXHAUSTIVE_MANTRA_TYPES


class ExhaustiveMantraTypesTests(unittest.TestCase):
    def test_all_twelve_yantras_have_distinct_geometric_study_diagrams(self):
        from core.remedy_catalog import YANTRAS
        self.assertEqual(len(YANTRAS), 12)
        self.assertEqual(len({item["diagram_type"] for item in YANTRAS}), 12)
        for item in YANTRAS:
            self.assertTrue(item["purpose"].strip())
            self.assertTrue(item["use"].strip())
            self.assertTrue(item["process"].strip())

    def test_every_mantra_has_four_script_presentations_and_guidance(self):
        from core.remedy_catalog import MANTRAS
        self.assertEqual(len(MANTRAS), 17)
        for item in MANTRAS:
            with self.subTest(name=item["name"]):
                for key in ("sanskrit", "bengali", "hindi", "roman", "purpose", "use", "process"):
                    self.assertTrue(item[key].strip(), key)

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

    def test_every_classification_row_includes_representative_mantra_examples(self):
        for row in EXHAUSTIVE_MANTRA_TYPES:
            with self.subTest(category=row["category"], purpose=row["purpose"]):
                self.assertTrue(row["examples"].strip())

    def test_tantric_initiatory_examples_do_not_expose_restricted_mantra_text(self):
        row = next(
            item for item in EXHAUSTIVE_MANTRA_TYPES
            if item["category"] == "Tāntrika Mantras"
            and item["purpose"] == "Mokṣa / Ādhyātmika Mantras"
        )
        self.assertIn("dīkṣā", row["examples"])
        self.assertIn("intentionally not reproduced", row["examples"])


if __name__ == "__main__":
    unittest.main()
