import unittest

from core.rajju_assessment import RAJJU_BY_NAKSHATRA, assess_rajju_pair


def chart(nakshatra, moon_longitude, moon_sign):
    return {
        "Vedic (Sidereal)": {
            "ascendant": "Aries",
            "moon_sign": moon_sign,
            "nakshatra": nakshatra,
            "pada": int(moon_longitude / (360 / 108)) % 4 + 1,
            "positions": {"Moon": moon_longitude},
        }
    }


class RajjuAssessmentTests(unittest.TestCase):
    def test_all_27_nakshatras_are_mapped_once(self):
        self.assertEqual(len(RAJJU_BY_NAKSHATRA), 27)
        self.assertEqual(set(RAJJU_BY_NAKSHATRA.values()),
                         {"Pada", "Kati", "Nabhi", "Kantha", "Sira"})

    def test_same_rajju_is_flagged(self):
        bride = chart("Ashwini", 2, "Aries")
        groom = chart("Ashlesha", 112, "Cancer")
        result = assess_rajju_pair(bride, groom)
        self.assertTrue(result["same_rajju"])
        self.assertFalse(result["traditional_agreement"])
        self.assertEqual(result["bride"]["rajju"], "Pada")

    def test_different_rajju_agrees_under_selected_table(self):
        bride = chart("Ashwini", 2, "Aries")
        groom = chart("Bharani", 15, "Aries")
        result = assess_rajju_pair(bride, groom)
        self.assertFalse(result["same_rajju"])
        self.assertTrue(result["traditional_agreement"])
        self.assertEqual(result["groom"]["rajju"], "Kati")

    def test_validates_nakshatra_against_moon_longitude(self):
        bride = chart("Ashwini", 15, "Aries")
        groom = chart("Bharani", 15, "Aries")
        with self.assertRaisesRegex(ValueError, "Nakshatra label"):
            assess_rajju_pair(bride, groom)


if __name__ == "__main__":
    unittest.main()
