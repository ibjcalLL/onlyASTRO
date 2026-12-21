"""Coverage for comparative synthesis and evidence-linked remedy guidance."""
import unittest

from core.astro_engine import _dignity_table
from core.special_comparative_report import build_special_comparative_report


class ComparativeSynthesisRemedyTests(unittest.TestCase):
    def test_outer_planet_without_classical_dignity_does_not_crash(self):
        rows = _dignity_table({"Uranus": 30.0, "Saturn": 300.0})
        self.assertEqual(rows[0]["dignity"], "not_classically_assigned")
        self.assertEqual(rows[1]["dignity"], "domicile")

    def test_remedies_skip_modern_planets_without_catalogue_entries(self):
        from core.astro_engine import remedies
        chart = {
            "strength_rows": [
                {"planet": "Uranus", "score": -5},
                {"planet": "Neptune", "score": -4},
                {"planet": "Saturn", "score": -1},
                {"planet": "Mars", "score": 0},
            ]
        }
        selected = remedies(chart)
        self.assertEqual([item["planet"] for item in selected], ["Saturn", "Mars"])

    def test_report_links_remedy_to_challenge_and_includes_process(self):
        chart = {
            "systems": {
                "Vedic (Sidereal)": {"ascendant": "Aries", "moon_sign": "Taurus",
                                     "nakshatra": "Rohini", "positions": {"Moon": 40}},
                "Western (Tropical)": {"sun_sign": "Leo", "moon_sign": "Gemini"},
                "KP-inspired": {"nakshatra_lord": "Moon", "sub_lord": "Venus"},
            },
            "strength_rows": [
                {"planet": "Jupiter", "sign": "Cancer", "house": 9, "score": 3},
                {"planet": "Saturn", "sign": "Cancer", "house": 8, "score": -1},
            ],
            "positions": {"Moon": 40},
        }
        numerology = {
            "Pythagorean": {"life_path": 6, "expression": 3,
                            "method": "Birth-date and name calculation."},
            "Chaldean": {"name_number": 5, "method": "Traditional letter grouping."},
        }
        palms = {
            "left": {"hand_shape": "Earth", "head_line": "straight"},
            "right": {"hand_shape": "Air", "heart_line": "curved"},
        }
        remedies = [{
            "planet": "Saturn",
            "yantra": "Shani Yantra",
            "mantra": ("ॐ शनैश्चराय नमः", "ওঁ শনৈশ্চরায় নমঃ",
                       "Om Shanaishcharaya Namah", "ॐ शनैश्चराय नमः"),
        }]

        report = build_special_comparative_report(chart, numerology, palms, remedies)

        self.assertIn("ASTROLOGY — METHOD-BY-METHOD COMPARISON", report)
        self.assertIn("NUMEROLOGY — METHOD-BY-METHOD COMPARISON", report)
        self.assertIn("PALMISTRY — METHOD-BY-METHOD COMPARISON", report)
        self.assertIn("ASTROLOGY + NUMEROLOGY + PALMISTRY — COMBINED COMPARISON", report)
        self.assertIn("INTEGRATED ASTROLOGY SYNTHESIS", report)
        self.assertIn("INTEGRATED NUMEROLOGY SYNTHESIS", report)
        self.assertIn("INTEGRATED PALMISTRY SYNTHESIS", report)
        self.assertIn("FOUR-DOMAIN INTEGRATION — MEASURED ASTRONOMY + THREE INTERPRETIVE TRADITIONS", report)
        self.assertIn("ASTRONOMY — MEASURED POSITION EVIDENCE", report)
        self.assertIn("Saturn is among the lower-scoring placements", report)
        self.assertIn("Traditional Yantra practice", report)
        self.assertIn("Mantra chanting method", report)
        self.assertIn("108 repetitions", report)
        self.assertIn("Om Shanaishcharaya Namah", report)


if __name__ == "__main__":
    unittest.main()
