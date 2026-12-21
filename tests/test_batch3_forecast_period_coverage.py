import unittest
from core.forecast_engine import build_future_forecast

class ForecastPeriodCoverageTests(unittest.TestCase):
    def setUp(self):
        self.chart={"ascendant":100.0,"strength_rows":[]}
    def test_yearly_forecast_contains_requested_year_window(self):
        report=build_future_forecast(self.chart,"1990-01-01",start_year=2027,years=2,forecast_kind="yearly")
        self.assertIn("Year 2027",report); self.assertIn("Year 2028",report)
    def test_monthly_forecast_contains_requested_month_window(self):
        report=build_future_forecast(self.chart,"1990-01-01",start_year=2027,years=1,forecast_kind="monthly")
        self.assertIn("January 2027",report); self.assertIn("December 2027",report)
    def test_invalid_forecast_kind_is_rejected(self):
        with self.assertRaises(ValueError):
            build_future_forecast(self.chart,"1990-01-01",start_year=2027,years=1,forecast_kind="daily")

if __name__=="__main__": unittest.main()
