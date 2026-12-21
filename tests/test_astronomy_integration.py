import unittest

from core.integrated_engine import build_integrated_comparison


class AstronomyIntegrationTests(unittest.TestCase):
    def test_astronomy_is_a_separate_evidence_domain_not_a_symbolic_vote(self):
        chart = {
            "astronomy": {
                "backend": "Astronomy Engine",
                "positions": {
                    "Sun": {"longitude_deg": 10.5, "latitude_deg": 0.1},
                    "Moon": {"longitude_deg": 42.0, "latitude_deg": -2.0},
                },
            },
            "strength_rows": [{"planet": "Mercury", "score": 2}],
        }
        result = build_integrated_comparison(
            chart, {"Pythagorean": {"life_path": 5}},
            {"left": {"hand_shape": "Air"}},
        )
        self.assertEqual(result["coverage"], "4/4 domains supplied usable evidence")
        self.assertIn("Astronomy", result["domains"])
        self.assertEqual(result["domains"]["Astronomy"]["positions"]["Sun"]["longitude_deg"], 10.5)
        self.assertEqual(result["domains"]["Astronomy"]["themes"], [])
        self.assertEqual(result["tradition_coverage"], "3/3 interpretive traditions supplied usable evidence")

    def test_astronomy_rejects_invalid_coordinates_and_does_not_invent_coverage(self):
        result = build_integrated_comparison(
            {"astronomy_positions": {
                "Sun": {"longitude_deg": 360.0, "latitude_deg": 0.0},
                "Moon": {"longitude_deg": float("nan"), "latitude_deg": 0.0},
                "Mars": "not-a-coordinate",
            }},
            {}, {},
        )
        self.assertFalse(result["domains"]["Astronomy"]["available"])
        self.assertEqual(result["domains"]["Astronomy"]["positions"], {})
        self.assertEqual(result["coverage"], "0/4 domains supplied usable evidence")

    def test_native_chart_longitude_mapping_is_recognized(self):
        result = build_integrated_comparison(
            {"systems": {"Vedic (Sidereal)": {"positions": {
                "Sun": 12.5, "Moon": 89.0, "Mars": 210.0,
            }}}},
            {}, {},
        )
        self.assertTrue(result["domains"]["Astronomy"]["available"])
        self.assertEqual(result["domains"]["Astronomy"]["positions"]["Moon"]["latitude_deg"], 0.0)

    def test_astronomy_only_does_not_create_cross_tradition_agreement(self):
        result = build_integrated_comparison(
            {"astronomy_positions": {
                "Sun": {"longitude_deg": 1.0, "latitude_deg": 0.0},
            }},
            {}, {},
        )
        self.assertEqual(result["available_domains"], 1)
        self.assertEqual(result["shared_themes"], [])
        self.assertEqual(result["agreement_strength"], "No cross-domain thematic overlap identified")


if __name__ == "__main__":
    unittest.main()
