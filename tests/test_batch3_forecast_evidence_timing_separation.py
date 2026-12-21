import unittest
from unittest.mock import patch
from core.integrated_forecast import build_integrated_forecast

class ForecastEvidenceTimingSeparationTests(unittest.TestCase):
    @patch("core.integrated_forecast.build_integrated_comparison",return_value={"domains":{}})
    @patch("core.integrated_forecast.build_future_forecast",return_value="forecast body")
    def test_integrated_forecast_discloses_single_dated_timing_basis(self,forecast,comparison):
        result=build_integrated_forecast(
            {"strength_rows":[]},"1990-01-01",
            numerology={"life_path":3},palms={"observations":["line"]},
            lang="en",start_year=2027,years=1,forecast_kind="yearly")
        self.assertIn("Only the astrology transit/dasha engine supplies dated forecast windows",result)
        forecast.assert_called_once(); comparison.assert_called_once()

    @patch("core.integrated_forecast.build_integrated_comparison", return_value={"domains": {}})
    @patch("core.integrated_forecast.build_future_forecast", return_value="forecast body")
    def test_partial_comparison_payload_uses_safe_summary_fallbacks(self, forecast, comparison):
        result = build_integrated_forecast(
            {"strength_rows": []}, "1990-01-01", lang="en",
            start_year=2027, years=1, forecast_kind="yearly",
        )
        self.assertIn("0/4 domains supplied usable evidence", result)
        self.assertIn("0/3 interpretive traditions supplied usable evidence", result)
        self.assertIn("Cross-domain themes require agreement", result)
        forecast.assert_called_once()
        comparison.assert_called_once()


if __name__ == "__main__":
    unittest.main()
("core.integrated_forecast.build_integrated_comparison", return_value={"domains": {}})
    @patch("core.integrated_forecast.build_future_forecast", return_value="forecast body")
    def test_partial_comparison_payload_uses_safe_summary_fallbacks(self, forecast, comparison):
        result = build_integrated_forecast(
            {"strength_rows": []}, "1990-01-01", lang="en",
            start_year=2027, years=1, forecast_kind="yearly",
        )
        self.assertIn("0/4 domains supplied usable evidence", result)
        self.assertIn("0/3 interpretive traditions supplied usable evidence", result)
        self.assertIn("Cross-domain themes require agreement", result)
        forecast.assert_called_once()
        comparison.assert_called_once()
