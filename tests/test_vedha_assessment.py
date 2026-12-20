import unittest

from core.vedha_assessment import VEDHA_PAIRS, VEDHA_TRIAD, assess_vedha_pair


def chart(nakshatra, longitude, moon_sign):
    return {"systems": {"Vedic (Sidereal)": {
        "ascendant": "Aries", "moon_sign": moon_sign,
        "nakshatra": nakshatra,
        "pada": int(longitude / (360 / 108)) % 4 + 1,
        "positions": {"Moon": longitude},
    }}}


class VedhaAssessmentTests(unittest.TestCase):
    def test_twelve_pairs_cover_twenty_four_unique_stars(self):
        stars = [star for pair in VEDHA_PAIRS for star in pair]
        self.assertEqual(len(stars), 24)
        self.assertEqual(len(set(stars)), 24)
        self.assertEqual(len(VEDHA_TRIAD), 3)
        self.assertTrue(set(stars).isdisjoint(VEDHA_TRIAD))

    def test_pair_is_mutual(self):
        a = chart("Ashwini", 1, "Aries")
        b = chart("Jyeshtha", 235, "Scorpio")
        result = assess_vedha_pair(a, b)
        reverse = assess_vedha_pair(b, a)
        self.assertTrue(result["vedha_present"])
        self.assertEqual(result["obstructing_relation"]["type"], "mutual_pair")
        self.assertIn("identifies an obstructing", result["interpretation"])
        self.assertEqual(result["vedha_present"], reverse["vedha_present"])

    def test_triad_members_are_mutually_flagged(self):
        cases = (
            (("Mrigashira", 54), ("Chitra", 174)),
            (("Chitra", 174), ("Dhanishta", 294)),
            (("Dhanishta", 294), ("Mrigashira", 54)),
        )
        signs = ("Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
                 "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces")
        for first, second in cases:
            a = chart(first[0], first[1], signs[int(first[1] // 30)])
            b = chart(second[0], second[1], signs[int(second[1] // 30)])
            self.assertTrue(assess_vedha_pair(a, b)["vedha_present"])

    def test_non_pair_has_no_obstructing_relation(self):
        a = chart("Ashwini", 1, "Aries")
        b = chart("Rohini", 41, "Taurus")
        result = assess_vedha_pair(a, b)
        self.assertFalse(result["vedha_present"])
        self.assertIsNone(result["obstructing_relation"])
        self.assertIn("No obstructing relation", result["interpretation"])

    def test_rejects_inconsistent_star_longitude(self):
        a = chart("Ashwini", 41, "Taurus")
        b = chart("Rohini", 41, "Taurus")
        with self.assertRaisesRegex(ValueError, "Nakshatra label"):
            assess_vedha_pair(a, b)


if __name__ == "__main__":
    unittest.main()
