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


if __name__ == "__main__":
    unittest.main()
