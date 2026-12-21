import unittest

from core.report_modes import (
    build_overall_prediction,
    build_numerology_report,
    build_palmistry_report,
)


class ReportModeTests(unittest.TestCase):
    def setUp(self):
        self.chart = {
            "strength_rows": [
                {"score": 3, "planet": "Jupiter", "sign": "Aries", "house": 1},
                {"score": -2, "planet": "Saturn", "sign": "Capricorn", "house": 8},
            ]
        }
        self.numerology = {
            "Pythagorean": {"life_path": 5, "birth_number": 2},
            "Indian Ank Jyotish": {"moolank": 2, "bhagyank": 5},
        }
        self.palms = {
            "left": {"life_line": "long", "head_line": "straight"},
            "right": {"life_line": "clear", "heart_line": "curved"},
        }

    def test_overall_prediction_includes_all_three_domains_and_remedy(self):
        report = build_overall_prediction(
            self.chart, self.numerology, self.palms,
            [{"planet": "Jupiter", "yantra": "Jupiter yantra",
              "mantra": ("ॐ गुरवे नमः", "", "Om Gurave Namah", "")}],
            "en",
        )
        self.assertIn("OVERALL LIFE OUTLOOK", report)
        self.assertIn("Numerology highlights", report)
        self.assertIn("Palmistry observations", report)
        self.assertIn("Jupiter yantra", report)
        self.assertIn("not a guaranteed event", report)

    def test_numerology_only_report_does_not_need_palm_data(self):
        report = build_numerology_report(self.numerology, "bn")
        self.assertIn("বিস্তারিত সংখ্যাতত্ত্ব প্রতিবেদন", report)
        self.assertIn("জীবনপথ সংখ্যা", report)

    def test_palmistry_only_report_is_bilingual_and_hand_specific(self):
        report = build_palmistry_report(self.palms, "hi")
        self.assertIn("विस्तृत हस्तरेखा रिपोर्ट", report)
        self.assertIn("बायाँ हाथ", report)
        self.assertIn("दायाँ हाथ", report)
        self.assertIn("जीवन रेखा", report)

    def test_all_three_languages_are_supported(self):
        for language in ("en", "bn", "hi"):
            self.assertTrue(build_overall_prediction(
                self.chart, self.numerology, self.palms, [], language
            ))


if __name__ == "__main__":
    unittest.main()
