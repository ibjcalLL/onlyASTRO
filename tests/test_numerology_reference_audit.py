import unittest

from core.native_numerology import (
    audit_numerology_reference_tables,
    hebrew_gematria,
    greek_isopsephy,
    katapayadi_value,
    numerology_specific_remedies,
)


class NativeNumerologyReferenceAuditTests(unittest.TestCase):
    def test_declared_reference_table_invariants_pass(self):
        audit = audit_numerology_reference_tables()
        self.assertTrue(audit["table_invariants_pass"], audit["issues"])
        self.assertEqual(audit["issue_count"], 0)
        self.assertTrue(audit["historical_source_review_required"])
        self.assertEqual(len(audit["systems_checked"]), 4)

    def test_katapayadi_native_scripts_preserve_consonant_values(self):
        bengali = katapayadi_value("কখগঘঙ", "bengali")
        devanagari = katapayadi_value("कखगघङ", "devanagari")
        self.assertEqual(bengali["digits_in_reading_order"], [1, 2, 3, 4, 5])
        self.assertEqual(devanagari["digits_in_reading_order"], [1, 2, 3, 4, 5])
        self.assertEqual(bengali["encoded_number"], 54321)
        self.assertEqual(devanagari["encoded_number"], 54321)

    def test_boolean_totals_are_not_accepted_as_numerology_results(self):
        self.assertEqual(numerology_specific_remedies({
            "Hebrew Gematria": {"system": "Hebrew Gematria", "total": True}
        }), [])

    def test_hebrew_standard_and_mispar_gadol_examples(self):
        self.assertEqual(hebrew_gematria("אבג")["total"], 6)
        self.assertEqual(hebrew_gematria("מלך")["total"], 90)
        self.assertEqual(hebrew_gematria("מלך", "gadol")["total"], 570)

    def test_greek_published_table_and_diacritic_examples(self):
        self.assertEqual(greek_isopsephy("ΑΒΓ")["total"], 6)
        self.assertEqual(greek_isopsephy("ϛϟϡ")["total"], 996)
        self.assertEqual(greek_isopsephy("λόγος")["total"], 373)

    def test_katapayadi_right_to_left_example(self):
        result = katapayadi_value("कखग", "devanagari")
        self.assertEqual(result["digits_in_reading_order"], [1, 2, 3])
        self.assertEqual(result["encoded_number"], 321)


if __name__ == "__main__":
    unittest.main()
