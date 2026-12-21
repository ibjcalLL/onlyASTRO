import unittest
from core.forecast_engine import build_future_forecast

class ForecastPayloadValidationTests(unittest.TestCase):
    def test_malformed_strength_scores_are_ignored(self):
        chart = {'ascendant': 100, 'strength_rows': [None, 'bad', {'planet': 'Saturn', 'score': 'high'}, {'planet': 'Mars', 'score': True}, {'planet': 'Rahu', 'score': float('nan')}, {'planet': 'Jupiter', 'score': 2}]}
        report = build_future_forecast(chart, '1990-01-01', start_year=2027, years=1, forecast_kind='yearly')
        self.assertIn('Jupiter', report)
        self.assertNotRegex(report.lower(), r"(?<![a-z])nan(?![a-z])")

    def test_non_finite_ascendant_is_rejected(self):
        with self.assertRaises(ValueError):
            build_future_forecast({'ascendant': float('inf')}, '1990-01-01', start_year=2027, years=1, forecast_kind='yearly')

    def test_invalid_birth_date_has_domain_error(self):
        with self.assertRaisesRegex(ValueError, 'ISO date'):
            build_future_forecast({'ascendant': 100}, 'not-a-date', start_year=2027, years=1, forecast_kind='yearly')

if __name__ == '__main__':
    unittest.main()