import unittest

from core.report_modes import build_overall_prediction


class ReportModeHardeningTests(unittest.TestCase):
    def test_malformed_strength_rows_and_unknown_language_are_safe(self):
        report = build_overall_prediction(
            {"strength_rows": [None, "bad", {"score": "high"}, {"score": True},
                               {"score": float("nan")}, {"score": 3, "planet": "Jupiter"}]},
            {}, {}, [], "unknown",
        )
        self.assertIn("OVERALL LIFE OUTLOOK", report)
        self.assertIn("Jupiter", report)
        self.assertNotIn("nan", report.lower())

    def test_partial_astrology_rows_render_with_safe_fallbacks(self):
        report = build_overall_prediction({"strength_rows": [{"score": 3}]}, {}, {}, [], "en")
        self.assertIn("Unknown planet", report)
        self.assertIn("unknown sign", report)


if __name__ == "__main__":
    unittest.main()
