import unittest

from core.divisional_charts import SIGNS, divisional_sign
from core.seventh_house_navamsa_assessment import assess_seventh_house_navamsa_pair


def chart(asc=0.0, moon=10.0):
    positions = {
        "Sun": 15.0, "Moon": moon, "Mars": 75.0, "Mercury": 105.0,
        "Jupiter": 135.0, "Venus": 255.0, "Saturn": 315.0,
    }
    return {
        "ascendant": asc,
        "systems": {
            "Vedic (Sidereal)": {
                "ascendant": SIGNS[int(asc // 30)],
                "moon_sign": SIGNS[int(moon // 30)],
                "nakshatra": ("Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira",
                              "Ardra", "Punarvasu", "Pushya", "Ashlesha", "Magha",
                              "Purva Phalguni", "Uttara Phalguni", "Hasta", "Chitra",
                              "Swati", "Vishakha", "Anuradha", "Jyeshtha", "Mula",
                              "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta",
                              "Shatabhisha", "Purva Bhadrapada", "Uttara Bhadrapada",
                              "Revati")[int(moon / (360 / 27))],
                "pada": int(moon / (360 / 108)) % 4 + 1,
                "positions": positions,
            },
            "Vedic Navamsa (D9)": {
                "planetary_signs": {
                    planet: divisional_sign(longitude, 9)
                    for planet, longitude in positions.items()
                },
                "method": "test fixture",
            },
        },
    }


class SeventhHouseNavamsaAssessmentTests(unittest.TestCase):
    def test_uses_real_chart_d9_schema_and_calculates_seventh_house(self):
        result = assess_seventh_house_navamsa_pair(chart(), chart(asc=30.0, moon=50.0))
        self.assertEqual(result["bride"]["d1"]["seventh_house_sign"], "Libra")
        self.assertEqual(result["bride"]["d1"]["seventh_house_lord"], "Venus")
        self.assertEqual(result["bride"]["d9"]["seventh_house_sign"], "Libra")
        self.assertIn("venus", result["bride"]["d9"])

    def test_comparison_is_descriptive_not_a_score(self):
        result = assess_seventh_house_navamsa_pair(chart(), chart())
        self.assertIn("d1_seventh_lord_same_sign", result["comparison"])
        self.assertNotIn("score", result)
        self.assertIn("not a compatibility score", " ".join(result["limitations"]))

    def test_rejects_missing_d9_data(self):
        invalid = chart()
        del invalid["systems"]["Vedic Navamsa (D9)"]
        with self.assertRaisesRegex(ValueError, "D9"):
            assess_seventh_house_navamsa_pair(invalid, chart())

    def test_rejects_invalid_ascendant_longitude(self):
        invalid = chart()
        invalid["ascendant"] = float("nan")
        with self.assertRaisesRegex(ValueError, "ascendant longitude"):
            assess_seventh_house_navamsa_pair(invalid, chart())


if __name__ == "__main__":
    unittest.main()
