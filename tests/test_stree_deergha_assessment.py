import unittest

from core.stree_deergha_assessment import assess_stree_deergha_pair


def chart(nakshatra, longitude, moon_sign):
    return {"systems": {"Vedic (Sidereal)": {
        "ascendant": "Aries", "moon_sign": moon_sign,
        "nakshatra": nakshatra,
        "pada": int(longitude / (360 / 108)) % 4 + 1,
        "positions": {"Moon": longitude},
    }}}


class StreeDeerghaAssessmentTests(unittest.TestCase):
    def test_primary_rule_starts_at_fourteenth_star(self):
        bride = chart("Ashwini", 1, "Aries")
        groom = chart("Chitra", 174, "Virgo")
        result = assess_stree_deergha_pair(bride, groom)
        self.assertEqual(result["count_bride_to_groom"], 14)
        self.assertEqual(result["status"], "favourable")
        self.assertTrue(result["primary_rule_met"])

    def test_partial_variant_band(self):
        bride = chart("Ashwini", 1, "Aries")
        groom = chart("Pushya", 94, "Cancer")
        result = assess_stree_deergha_pair(bride, groom)
        self.assertEqual(result["count_bride_to_groom"], 8)
        self.assertEqual(result["status"], "partial")
        self.assertFalse(result["primary_rule_met"])
        self.assertTrue(result["reported_variant_met"])

    def test_below_variant_threshold(self):
        bride = chart("Ashwini", 1, "Aries")
        groom = chart("Krittika", 35, "Taurus")
        result = assess_stree_deergha_pair(bride, groom)
        self.assertEqual(result["count_bride_to_groom"], 3)
        self.assertEqual(result["status"], "not_met")

    def test_wraps_from_revati_to_bharani(self):
        bride = chart("Revati", 359, "Pisces")
        groom = chart("Bharani", 14, "Aries")
        result = assess_stree_deergha_pair(bride, groom)
        self.assertEqual(result["count_bride_to_groom"], 3)

    def test_rejects_inconsistent_chart_data(self):
        bride = chart("Ashwini", 41, "Taurus")
        groom = chart("Krittika", 41, "Taurus")
        with self.assertRaisesRegex(ValueError, "Nakshatra label"):
            assess_stree_deergha_pair(bride, groom)


if __name__ == "__main__":
    unittest.main()
