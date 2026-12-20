import unittest

from core.manglik_assessment import assess_manglik_chart, compare_manglik_charts


def chart(asc=10, mars=190, moon=40, venus=70):
    return {
        "ascendant": float(asc),
        "systems": {"Vedic (Sidereal)": {
            "positions": {"Mars": float(mars), "Moon": float(moon), "Venus": float(venus)}
        }},
    }


class ManglikAssessmentTests(unittest.TestCase):
    def test_flags_mars_in_seventh_from_lagna(self):
        result = assess_manglik_chart(chart(asc=10, mars=190))
        self.assertEqual(result["placements"][0]["house"], 7)
        self.assertTrue(result["lagna_manglik_indication"])

    def test_does_not_flag_mars_in_third_from_lagna(self):
        result = assess_manglik_chart(chart(asc=10, mars=70))
        self.assertEqual(result["placements"][0]["house"], 3)
        self.assertFalse(result["lagna_manglik_indication"])

    def test_reports_moon_and_venus_references_separately(self):
        result = assess_manglik_chart(chart())
        self.assertEqual([x["reference"] for x in result["placements"]],
                         ["Lagna", "Moon", "Venus"])

    def test_dignity_is_observation_not_cancellation(self):
        result = assess_manglik_chart(chart(asc=10, mars=280))
        self.assertIn("Mars occupies its traditional exaltation sign.",
                      result["dignity_observations"])
        self.assertIn("Mars dignity is shown as an observation only",
                      " ".join(result["limitations"]))

    def test_comparison_does_not_make_marriage_verdict(self):
        result = compare_manglik_charts(chart(mars=190), chart(mars=70))
        self.assertTrue(result["one_lagna_flagged"])
        self.assertIn("not a compatibility verdict", result["note"])

    def test_rejects_missing_mars(self):
        value = chart()
        value["systems"]["Vedic (Sidereal)"]["positions"].pop("Mars")
        with self.assertRaisesRegex(ValueError, "Mars"):
            assess_manglik_chart(value)


if __name__ == "__main__":
    unittest.main()
