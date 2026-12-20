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

    def test_summary_includes_seventh_house_and_navamsa_comparison(self):
        assessment = {
            "system": "Seventh-house and Navamsa comparison",
            "convention": "Whole-sign D1 and D9 mapping.",
            "bride": {
                "d1": {"ascendant": "Aries", "seventh_house_sign": "Libra", "seventh_house_lord": "Venus", "seventh_lord_sign": "Taurus", "seventh_lord_house_from_ascendant": 2, "seventh_house_occupants": [], "venus": {"sign": "Taurus", "house": 2}, "jupiter": {"sign": "Cancer", "house": 4}},
                "d9": {"ascendant": "Leo", "seventh_house_sign": "Aquarius", "seventh_house_lord": "Saturn", "seventh_lord_sign": "Capricorn", "seventh_lord_house_from_ascendant": 6, "seventh_house_occupants": ["Saturn"], "venus": {"sign": "Pisces", "house": 8}, "jupiter": {"sign": "Sagittarius", "house": 5}},
            },
            "groom": {
                "d1": {"ascendant": "Taurus", "seventh_house_sign": "Scorpio", "seventh_house_lord": "Mars", "seventh_lord_sign": "Cancer", "seventh_lord_house_from_ascendant": 3, "seventh_house_occupants": ["Moon"], "venus": {"sign": "Gemini", "house": 2}, "jupiter": {"sign": "Pisces", "house": 11}},
                "d9": {"ascendant": "Virgo", "seventh_house_sign": "Pisces", "seventh_house_lord": "Jupiter", "seventh_lord_sign": "Cancer", "seventh_lord_house_from_ascendant": 11, "seventh_house_occupants": ["Jupiter"], "venus": {"sign": "Libra", "house": 2}, "jupiter": {"sign": "Cancer", "house": 11}},
            },
            "comparison": {"d1_seventh_lord_same_sign": False, "d9_seventh_lord_same_sign": False},
            "limitations": ["Descriptive only; no compatibility score."],
        }
        summary = format_ashtakoota_summary(self.sample(), seventh_navamsa=assessment)
        self.assertIn("SEVENTH-HOUSE AND NAVAMSA COMPARISON", summary)
        self.assertIn("D1 seventh-house lord: Venus in Taurus (house 2)", summary)
        self.assertIn("D9 seventh-house lord: Saturn in Capricorn (house 6)", summary)

    def test_vedha_report_label_matches_obstruction_flag(self):
        base = {
            "system": "Vedha Porutham",
            "convention": "Selected mutual list.",
            "bride_nakshatra": "Ashwini",
            "groom_nakshatra": "Jyeshtha",
            "vedha_present": True,
            "obstructing_relation": {"type": "mutual_pair", "stars": ["Ashwini", "Jyeshtha"]},
            "interpretation": "Obstructing relation identified.",
            "limitations": [],
        }
        summary = format_ashtakoota_summary(self.sample(), vedha=base)
        self.assertIn("Vedha relation identified: Yes", summary)
        base["vedha_present"] = False
        base["obstructing_relation"] = None
        summary = format_ashtakoota_summary(self.sample(), vedha=base)
        self.assertIn("Vedha relation identified: No", summary)

    def test_rejects_non_finite_total_score(self):
        result = self.sample()
        result["total_points"] = float("nan")
        with self.assertRaisesRegex(ValueError, "finite"):
            format_ashtakoota_summary(result)

    def test_rejects_non_finite_koota_score(self):
        result = self.sample()
        result["kootas"][0]["points"] = float("inf")
        with self.assertRaisesRegex(ValueError, "finite"):
            format_ashtakoota_summary(result)

    def test_rejects_koota_score_above_its_maximum(self):
        result = self.sample()
        result["kootas"][0]["points"] = 1.5
        with self.assertRaisesRegex(ValueError, "internally consistent"):
            format_ashtakoota_summary(result)

    def test_rejects_total_that_disagrees_with_koota_scores(self):
        result = self.sample()
        result["total_points"] = 27
        with self.assertRaisesRegex(ValueError, "internally consistent"):
            format_ashtakoota_summary(result)


if __name__ == "__main__":
    unittest.main()
