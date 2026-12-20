import unittest
from core.native_numerology import (
    hebrew_gematria, greek_isopsephy, katapayadi_value,
    calculate_native_script_numerology, numerology_specific_remedies,
)

class NativeNumerologyTests(unittest.TestCase):
    def test_hebrew_standard_and_final_forms(self):
        self.assertEqual(hebrew_gematria("אבג")["total"], 6)
        self.assertEqual(hebrew_gematria("ך", "standard")["total"], 20)
        self.assertEqual(hebrew_gematria("ך", "gadol")["total"], 500)

    def test_hebrew_niqqud_is_ignored(self):
        self.assertEqual(hebrew_gematria("שָׁלוֹם")["total"], 376)

    def test_greek_isopsephy_native_letters_and_archaic_signs(self):
        self.assertEqual(greek_isopsephy("ΑΒΓ")["total"], 6)
        self.assertEqual(greek_isopsephy("ϛϟϡ")["total"], 996)

    def test_greek_final_sigma(self):
        self.assertEqual(greek_isopsephy("λόγος")["total"], 373)

    def test_katapayadi_bengali_and_devanagari(self):
        self.assertEqual(katapayadi_value("কখগ", "bengali")["encoded_number"], 321)
        self.assertEqual(katapayadi_value("कखग", "devanagari")["encoded_number"], 321)

    def test_script_detection_does_not_use_latin_proxy(self):
        got = calculate_native_script_numerology("বাংলা संस्कृत שלום αβγ")
        self.assertIn("Native Bengali numerology", got)
        self.assertIn("Native Devanagari/Sanskrit numerology", got)
        self.assertIn("Hebrew Gematria", got)
        self.assertIn("Greek Isopsephy", got)

    def test_remedies_are_system_scoped_and_non_prescriptive(self):
        result = numerology_specific_remedies({
            "Hebrew Gematria": hebrew_gematria("אבג"),
            "Greek Isopsephy": greek_isopsephy("ΑΒΓ"),
            "Native Bengali numerology": katapayadi_value("কখগ", "bengali"),
        })
        self.assertEqual(len(result), 3)
        self.assertTrue(all("No gemstone" in item["caution"] for item in result))

    def test_comparative_calculator_includes_native_script_methods(self):
        from core.comparative_readings import calculate_numerology
        result = calculate_numerology("שלום ΑΒΓ বাংলা संस्कृत", "2000-01-01")
        self.assertIn("Hebrew Gematria", result)
        self.assertIn("Greek Isopsephy", result)
        self.assertIn("Native Bengali numerology", result)
        self.assertIn("Native Devanagari/Sanskrit numerology", result)
        self.assertIn("Numerology-specific guidance", result)

    def test_native_script_input_requires_bounded_text(self):
        from core.native_numerology import calculate_native_script_numerology
        with self.assertRaises(TypeError):
            calculate_native_script_numerology(None)
        with self.assertRaises(ValueError):
            calculate_native_script_numerology("x" * 257)

    def test_invalid_input_is_rejected(self):
        with self.assertRaises(ValueError):
            hebrew_gematria("hello")
        with self.assertRaises(ValueError):
            greek_isopsephy("hello")

if __name__ == "__main__":
    unittest.main()
