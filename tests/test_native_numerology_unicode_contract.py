import unittest

from core.native_numerology import greek_isopsephy, hebrew_gematria


class NativeNumerologyUnicodeContractTests(unittest.TestCase):
    def test_greek_tonos_and_combining_diacritics_normalize_consistently(self):
        self.assertEqual(greek_isopsephy("Άλφα")["total"], greek_isopsephy("Α\u0301λφα")["total"])

    def test_final_sigma_and_medial_sigma_have_same_value(self):
        self.assertEqual(greek_isopsephy("σος")["total"], greek_isopsephy("σοσ")["total"])

    def test_hebrew_niqqud_is_ignored(self):
        self.assertEqual(hebrew_gematria("אבג")["total"], hebrew_gematria("אָבָג")["total"])

    def test_hebrew_final_letters_have_standard_values(self):
        self.assertEqual(hebrew_gematria("ךםןףץ")["total"], 280)


if __name__ == "__main__":
    unittest.main()
