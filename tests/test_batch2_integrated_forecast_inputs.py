import unittest
from unittest.mock import patch

from core.integrated_forecast import build_integrated_forecast


class IntegratedForecastInputTests(unittest.TestCase):
    def test_non_mapping_chart_is_rejected_before_calculation(self):
        with self.assertRaisesRegex(TypeError, "Chart input"):
            build_integrated_forecast(None, "2000-01-01")

    def test_non_string_birth_date_is_rejected(self):
        with self.assertRaisesRegex(TypeError, "Birth date"):
            build_integrated_forecast({}, 20000101)

    def test_invalid_iso_birth_date_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "ISO-8601"):
            build_integrated_forecast({}, "01-01-2000")

    def test_unsupported_forecast_kind_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "forecast_kind"):
            build_integrated_forecast({}, "2000-01-01", forecast_kind="daily")


if __name__ == "__main__":
    unittest.main()
