import unittest
from unittest.mock import patch

from core.integrated_forecast import build_integrated_forecast
from core.special_comparative_report import build_special_comparative_report


class ComparativeIntegratedPipelineTests(unittest.TestCase):
    def test_comparative_report_and_forecast_share_the_same_domain_inputs(self):
        chart = {
            "ascendant": 100.0,
            "systems": {"Vedic (Sidereal)": {"ascendant": "Cancer"}},
            "strength_rows": [
                {"planet": "Mercury", "sign": "Gemini", "house": 3, "score": 2}
            ],
        }
        numerology = {
            "Pythagorean": {"life_path": 5},
            "Native Bengali numerology": {"encoded_number": 5},
        }
        palms = {
            "left": {"head_line": "straight", "hand_shape": "Air"},
            "right": {"heart_line": "curved"},
        }
        remedies = [{"planet": "Mercury", "yantra": "Budha Yantra",
                     "mantra": ("ॐ बुधाय नमः", "ওঁ বুধায় নমঃ",
                                "Om Budhaya Namah", "Salutation to Mercury.")}]

        report = build_special_comparative_report(
            chart, numerology, palms, remedies, "en"
        )
        with patch(
            "core.integrated_forecast.build_future_forecast",
            return_value="DATED FORECAST FIXTURE",
        ):
            forecast = build_integrated_forecast(
                chart, "1990-01-01", numerology, palms, remedies,
                lang="en", start_year=2027, years=1,
            )

        self.assertIn("ASTROLOGY — METHOD-BY-METHOD COMPARISON", report)
        self.assertIn("NUMEROLOGY — METHOD-BY-METHOD COMPARISON", report)
        self.assertIn("PALMISTRY — METHOD-BY-METHOD COMPARISON", report)
        self.assertIn("FOUR-DOMAIN INTEGRATION — MEASURED ASTRONOMY + THREE INTERPRETIVE TRADITIONS", report)
        self.assertIn("ASTRONOMY — MEASURED POSITION EVIDENCE", report)
        self.assertIn("3/4 domains supplied usable evidence", forecast)
        self.assertIn("Astronomy: missing", forecast)
        self.assertIn("3/3 interpretive traditions supplied usable evidence", forecast)
        self.assertIn("DATED FORECAST FIXTURE", forecast)
        self.assertIn("Native Bengali numerology", report)

    def test_missing_domain_is_not_reported_as_negative_confirmation(self):
        chart = {"strength_rows": [{"planet": "Mercury", "score": 2}]}
        report = build_special_comparative_report(chart, {}, {}, [], "en")
        self.assertIn("No cross-domain thematic overlap identified", report)
        self.assertIn("No usable input is available", report)


if __name__ == "__main__":
    unittest.main()
