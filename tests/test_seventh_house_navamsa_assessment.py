import unittest

from core.seventh_house_navamsa_assessment import assess_seventh_house_navamsa_pair


def chart(asc=0.0, moon=10.0, d9_overrides=None):
    signs = ("Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
             "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces")
    positions = {
        "Sun": 15.0, "Moon": moon, "Mars": 75.0, "Mercury": 105.0,
        "Jupiter": 135.0, "Venus": 255.0, "Saturn": 315.0,
    }
    d9 = {planet: signs[int(value // 30)] for planet, value in positions.items()}
    d9.update(d9_overrides or {})
    return {
        "ascendant": asc,
        "systems": {
            "Vedic (Sidereal)": {
                "ascendant": signs[int(asc // 30)],
                "moon_sign": signs[int(moon // 30)],
                "nakshatra": ("Ashwini", "Bharani", "Krittika", "Rohini")[int(moon / (360 / 27))],
                "pada": 1,
                "positions": positions,
            },
            "Vedic Divisional Charts": {"charts": {"D9": d9}},
        },
    }


class SeventhHouseNavamsaAssessmentTests(unittest.TestCase):
    def test_extracts_d1_and_d9_seventh_house_lords(self):
        result = assess_seventh_house_navamsa_pair(chart(), chart(asc=30.0, moon=50.0))
        bride = result["bride"]
        self.assertEqual(bride["d1"]["seventh_house_sign"], "Libra")
        self.assertEqual(bride["d1"]["seventh_house_lord"], "Venus")
        self.assertEqual(bride["d9"]["seventh_house_sign"], "Libra")
        self.assertIn("venus", bride["d9"])

    def test_reports_descriptive_pair_comparison_without_score(self):
        result = assess_seventh_house_navamsa_pair(chart(), chart())
        self.assertTrue(result["comparison"]["d1_seventh_lord_same_sign"])
        self.assertNotIn("score", result)
        self.assertIn("not a compatibility score", " ".join(result["limitations"]))

    def test_rejects_missing_d9_data(self):
        invalid = chart()
        del invalid["systems"]["Vedic Divisional Charts"]
        with self.assertRaisesRegex(ValueError, "D9"):
            assess_seventh_house_navamsa_pair(invalid, chart())

    def test_rejects_invalid_ascendant_longitude(self):
        invalid = chart()
        invalid["ascendant"] = float("nan")
        with self.assertRaisesRegex(ValueError, "ascendant longitude"):
            assess_seventh_house_navamsa_pair(invalid, chart())


if __name__ == "__main__":
    unittest.main()
