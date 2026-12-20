import unittest
from datetime import date
from core.comparative_readings import calculate_numerology
from core.native_numerology import (
    hebrew_gematria, greek_isopsephy, bengali_katapayadi,
    sanskrit_katapayadi, numerology_remedy_guidance,
)

class NativeNumerologyTests(unittest.TestCase):
    def test_hebrew_mispar_hechrechi_and_final_forms(self):
        a = hebrew_gematria("אבג")
        self.assertEqual(a["total"], 6)
        self.assertEqual(hebrew_gematria("ך")["total"], 20)
        self.assertEqual(a["system"], "Hebrew Gematria — Mispar Hechrechi")

    def test_greek_milesian_values_and_archaic_symbols(self):
        self.assertEqual(greek_isopsephy("αβγ")["total"], 6)
        self.assertEqual(greek_isopsephy("ϛ")["total"], 6)
        self.assertEqual(greek_isopsephy("ϟ")["total"], 90)
        self.assertEqual(greek_isopsephy("ϡ")["total"], 900)

    def test_native_bengali_katapayadi(self):
        result = bengali_katapayadi("কখগ")
        self.assertEqual(result["digit_sequence"], "123")
        self.assertEqual(result["total"], 6)

    def test_sanskrit_katapayadi_reverse_reading(self):
        result = sanskrit_katapayadi("कखग")
        self.assertEqual(result["digit_sequence"], "123")
        self.assertEqual(result["katapayadi_reading"], "321")
        self.assertEqual(result["katapayadi_integer"], 321)

    def test_script_detection_in_public_calculator(self):
        bn = calculate_numerology("বাংলা", date(2000,1,1))
        self.assertIn("Bengali-script Katapayadi", bn)
        self.assertNotIn("Hebrew Gematria", bn)
        he = calculate_numerology("אבג", date(2000,1,1))
        self.assertIn("Hebrew Gematria", he)
        self.assertNotIn("Hebrew Gematria (Latin proxy)", he)
        gr = calculate_numerology("ΑΒΓ", date(2000,1,1))
        self.assertIn("Greek Isopsephy", gr)
        sa = calculate_numerology("कखग", date(2000,1,1))
        self.assertIn("Sanskrit/Devanagari Katapayadi", sa)

    def test_remedies_are_bounded_to_indian_ank_jyotish(self):
        data = {"Indian Ank Jyotish (birth-number layer)": {"moolank": 8, "bhagyank": 5}}
        guidance = numerology_remedy_guidance(data)
        self.assertEqual([x["planet"] for x in guidance["indian_ank_jyotish"]], ["Saturn","Mercury"])
        self.assertIn("do not have one universally accepted", guidance["other_systems_note"])

if __name__ == "__main__":
    unittest.main()
