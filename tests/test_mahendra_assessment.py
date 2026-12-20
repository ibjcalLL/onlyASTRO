import unittest

from core.mahendra_assessment import MAHENDRA_FAVOURABLE_COUNTS, assess_mahendra_pair


def chart(nakshatra, longitude, moon_sign):
    return {"systems": {"Vedic (Sidereal)": {
        "ascendant": "Aries", "moon_sign": moon_sign,
        "nakshatra": nakshatra,
        "pada": int(longitude / (360 / 108)) % 4 + 1,
        "positions": {"Moon": longitude},
    }}}


class MahendraAssessmentTests(unittest.TestCase):
    def test_selected_favourable_counts(self):
        self.assertEqual(MAHENDRA_FAVOURABLE_COUNTS, {4, 7, 10, 13, 16, 19, 22, 25})

    def test_inclusive_bride_to_groom_count(self):
        bride = chart("Ashwini", 1, "Aries")
        groom = chart("Krittika", 35, "Taurus")
        result = assess_mahendra_pair(bride, groom)
        self.assertEqual(result["count_bride_to_groom"], 3)
        self.assertFalse(result["favourable_count"])

    def test_favourable_count(self):
        bride = chart("Ashwini", 1, "Aries")
        groom = chart("Punarvasu", 81, "Gemini")
        result = assess_mahendra_pair(bride, groom)
        self.assertEqual(result["count_bride_to_groom"], 7)
        self.assertTrue(result["favourable_count"])

    def test_wraps_across_end_of_nakshatra_cycle(self):
        bride = chart("Revati", 359, "Pisces")
        groom = chart("Bharani", 14, "Aries")
        result = assess_mahendra_pair(bride, groom)
        self.assertEqual(result["count_bride_to_groom"], 3)

    def test_rejects_inconsistent_chart_data(self):
        bride = chart("Ashwini", 41, "Taurus")
        groom = chart("Krittika", 35, "Taurus")
        with self.assertRaisesRegex(ValueError, "Nakshatra label"):
            assess_mahendra_pair(bride, groom)


if __name__ == "__main__":
    unittest.main()
