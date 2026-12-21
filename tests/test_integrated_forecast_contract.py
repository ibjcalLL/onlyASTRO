import unittest
from unittest.mock import patch
from core.integrated_forecast import build_integrated_forecast

class IntegratedForecastContractTests(unittest.TestCase):
    def test_invalid_iso_date_is_rejected_before_domain_comparison(self):
        with self.assertRaisesRegex(ValueError, 'ISO-8601'):
            build_integrated_forecast({}, '21-12-2026')

    @patch('core.integrated_forecast.build_future_forecast', return_value='BODY')
    def test_unknown_language_falls_back_to_english_labels(self, forecast):
        result = build_integrated_forecast({'strength_rows': []}, '1990-01-01', lang='xx')
        self.assertIn('COMPARATIVE EVIDENCE COVERAGE', result)
        forecast.assert_called_once()

if __name__ == '__main__':
    unittest.main()