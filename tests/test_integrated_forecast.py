import unittest
from unittest.mock import patch

from core.integrated_forecast import build_integrated_forecast


class IntegratedForecastBridgeTests(unittest.TestCase):
    @patch("core.integrated_forecast.build_future_forecast", return_value="FORECAST BODY")
    def test_bridge_reports_domain_coverage_and_timing_limit(self, forecast):
        chart = {"strength_rows": [{"planet": "Mercury", "score": 2}]}
        numerology = {"Pythagorean": {"life_path": 5}}
        palms = {"left": {"head_line": "straight"}, "right": {}}
        result = build_integrated_forecast(
            chart, "1990-01-01", numerology, palms, lang="en",
            start_year=2027, years=2,
        )
        self.assertIn("3/4 domains supplied usable evidence", result)
        self.assertIn("Astronomy: missing", result)
        self.assertIn("Astrology: available", result)
        self.assertIn("3/3 interpretive traditions supplied usable evidence", result)
        self.assertIn("Only the astrology transit/dasha engine", result)
        self.assertTrue(result.endswith("FORECAST BODY"))
        forecast.assert_called_once()

    def test_invalid_forecast_kind_is_rejected_before_engine_call(self):
        with self.assertRaises(ValueError):
            build_integrated_forecast({}, "1990-01-01", forecast_kind="quarterly")

    def test_invalid_chart_is_rejected(self):
        with self.assertRaises(TypeError):
            build_integrated_forecast([], "1990-01-01")


if __name__ == "__main__":
    unittest.main()
