import unittest

from core.traditional_remedy_report import build_traditional_remedy_report


class TraditionalRemedyReportTests(unittest.TestCase):
    def test_groups_are_based_on_strength_and_problem_thresholds(self):
        chart = {"strength_rows": [
            {"planet": "Jupiter", "score": 3, "house": 9},
            {"planet": "Saturn", "score": -2, "house": 8},
            {"planet": "Mars", "score": -1, "house": 3},
            {"planet": "Sun", "score": 0, "house": 1},
        ]}
        report = build_traditional_remedy_report(chart)
        strong, weak, problem = report.split("STRONG POINTS", 1)[1].split("WEAK POINTS", 1)[0], report.split("WEAK POINTS", 1)[1].split("PROBLEM POINTS", 1)[0], report.split("PROBLEM POINTS", 1)[1]
        self.assertIn("Jupiter", strong)
        self.assertNotIn("Saturn", strong)
        self.assertIn("Saturn", weak)
        self.assertIn("Mars", weak)
        self.assertIn("Saturn", problem)
        self.assertNotIn("Mars", problem)
        self.assertNotIn("Sun —", report)

    def test_empty_chart_is_safe_and_trilingual(self):
        for lang, expected in (("en", "TRADITIONAL REMEDIES"), ("bn", "ঐতিহ্যগত প্রতিকার"), ("hi", "पारंपरिक उपाय")):
            with self.subTest(lang=lang):
                report = build_traditional_remedy_report({}, lang)
                self.assertIn(expected, report)
                self.assertIn("no", report.lower() if lang == "en" else report) if lang == "en" else None

    def test_unknown_language_falls_back_to_english(self):
        self.assertIn("TRADITIONAL REMEDIES", build_traditional_remedy_report({}, "fr"))


if __name__ == "__main__":
    unittest.main()
