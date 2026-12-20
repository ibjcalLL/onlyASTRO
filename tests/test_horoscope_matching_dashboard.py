import unittest

from core.horoscope_matching_workflow import format_ashtakoota_summary


class HoroscopeMatchingDashboardTests(unittest.TestCase):
    def sample(self):
        names = ("Varna", "Vashya", "Tara", "Yoni", "Graha Maitri", "Gana", "Bhakoot", "Nadi")
        maxima = (1, 2, 3, 4, 5, 6, 7, 8)
        return {
            "system": "Ashtakoota / Guna Milan",
            "total_points": 28,
            "maximum_points": 36,
            "traditional_minimum_reference": 18,
            "table_convention": "Muhurta Chintamani-based",
            "kootas": [
                {"name": name, "bride": "A", "groom": "B", "points": maximum - 1,
                 "maximum": maximum, "explanation": "Traditional factor."}
                for name, maximum in zip(names, maxima)
            ],
            "exceptions_to_review": ["Review traditional parihara."],
            "limitations": ["Not a guarantee."],
        }

    def test_summary_contains_all_eight_factors_and_total(self):
        summary = format_ashtakoota_summary(self.sample())
        self.assertIn("TOTAL SCORE: 28 / 36", summary)
        for name in ("Varna", "Vashya", "Tara", "Yoni", "Graha Maitri", "Gana", "Bhakoot", "Nadi"):
            self.assertIn(name, summary)
        self.assertIn("Review traditional parihara.", summary)


    def test_summary_includes_manglik_placements_when_supplied(self):
        manglik = {
            "system": "Manglik / Kuja placement assessment",
            "bride": {"placements": [
                {"reference": "Lagna", "mars_sign": "Libra", "house": 7, "flagged_house": True}
            ], "limitations": ["Lineage rules vary."], "dignity_observations": []},
            "groom": {"placements": [
                {"reference": "Lagna", "mars_sign": "Gemini", "house": 3, "flagged_house": False}
            ], "limitations": ["Lineage rules vary."], "dignity_observations": []},
            "both_lagna_flagged": False,
            "one_lagna_flagged": True,
            "note": "Not a verdict.",
        }
        summary = format_ashtakoota_summary(self.sample(), manglik=manglik)
        self.assertIn("MANGLIK / KUJA PLACEMENT REVIEW", summary)
        self.assertIn("Exactly one chart shows a Lagna-based indication: Yes", summary)
        self.assertIn("house 7", summary)

    def test_rejects_incomplete_koota_list(self):
        result = self.sample()
        result["kootas"] = result["kootas"][:7]
        with self.assertRaisesRegex(ValueError, "all eight"):
            format_ashtakoota_summary(result)

    def test_rejects_out_of_range_score(self):
        result = self.sample()
        result["total_points"] = 37
        with self.assertRaisesRegex(ValueError, "0–36"):
            format_ashtakoota_summary(result)

    def test_summary_includes_stree_deergha_assessment(self):
        assessment = {
            "system": "Stree Deergha Porutham",
            "convention": "Bride-to-groom inclusive count; primary threshold above 13.",
            "bride_nakshatra": "Ashwini",
            "groom_nakshatra": "Chitra",
            "count_bride_to_groom": 14,
            "primary_rule_met": True,
            "reported_variant_met": True,
            "interpretation": "Primary threshold met.",
            "limitations": ["Regional rules vary."],
        }
        summary = format_ashtakoota_summary(self.sample(), stree_deergha=assessment)
        self.assertIn("STREE DEERGHA PORUTHAM", summary)
        self.assertIn("Inclusive bride-to-groom count: 14", summary)
        self.assertIn("Primary beyond-13 rule met: Yes", summary)


if __name__ == "__main__":
    unittest.main()
