"""Tests for chart-driven Dasha birth-time sensitivity orchestration."""
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from core.dasha_chart_sensitivity import compare_birth_time_chart_sensitivity


class DashaChartSensitivityTests(unittest.TestCase):
    def test_recalculates_each_candidate_and_reports_provenance(self):
        start = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)
        charts = [
            {"positions": {"Moon": 12.0}},
            {"positions": {"Moon": 13.0}},
        ]
        with patch(
            "core.dasha_chart_sensitivity.calculate_chart",
            side_effect=charts,
        ) as calculate:
            result = compare_birth_time_chart_sensitivity([
                {"label": "earlier", "birth_utc": start},
                {"label": "later", "birth_utc": start + timedelta(minutes=5)},
            ], 22.5726, 88.3639)

        self.assertEqual(calculate.call_count, 2)
        self.assertEqual(result["calculation_provenance"]["recalculated_chart_count"], 2)
        self.assertEqual(result["samples"][0]["moon_sidereal_longitude"], 12.0)
        self.assertEqual(result["samples"][1]["moon_sidereal_longitude"], 14.0)
        self.assertFalse(result["comparisons_to_baseline"][0]["nakshatra_changed"])

    def test_rejects_unconfirmed_invalid_coordinates(self):
        start = datetime(2000, 1, 1, tzinfo=timezone.utc)
        samples = [
            {"label": "a", "birth_utc": start},
            {"label": "b", "birth_utc": start + timedelta(minutes=1)},
        ]
        with self.assertRaises(ValueError):
            compare_birth_time_chart_sensitivity(samples, 91, 0)
        with self.assertRaises(TypeError):
            compare_birth_time_chart_sensitivity(samples, True, 0)

    def test_rejects_naive_candidate_time(self):
        samples = [
            {"label": "a", "birth_utc": datetime(2000, 1, 1)},
            {"label": "b", "birth_utc": datetime(2000, 1, 1, 0, 1, tzinfo=timezone.utc)},
        ]
        with self.assertRaises(ValueError):
            compare_birth_time_chart_sensitivity(samples, 22.5, 88.3)


if __name__ == "__main__":
    unittest.main()
