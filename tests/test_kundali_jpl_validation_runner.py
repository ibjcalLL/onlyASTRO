"""Tests for multi-body archived Horizons validation orchestration."""
import unittest

from core.kundali_jpl_validation_runner import compare_horizons_fixtures


def fixture(body, target_id, offset):
    return {
        "source": "NASA/JPL Horizons API",
        "api_endpoint": "https://ssd.jpl.nasa.gov/api/horizons.api",
        "api_signature": {"version": "test-fixture-v1"},
        "target": body, "target_id": target_id,
        "centre": "Earth geocentre (500@399)",
        "ephemeris_type": "OBSERVER", "time_scale": "TT", "quantity": 31,
        "api_parameters": {
            "CENTER": "500@399", "TIME_TYPE": "TT",
            "EPHEM_TYPE": "OBSERVER", "QUANTITIES": "'31'",
        },
        "values": [
            {"julian_day_tt": 2451545.0, "longitude_deg": offset,
             "latitude_deg": 0.0},
            {"julian_day_tt": 2451546.0, "longitude_deg": offset + 1.0,
             "latitude_deg": 0.1},
        ],
    }


class JPLValidationRunnerTests(unittest.TestCase):
    def setUp(self):
        self.fixtures = [fixture("Sun", "10", 10.0), fixture("Moon", "301", 20.0)]

    def calculator(self, jd):
        return {
            "Sun": {"longitude_deg": 10.0 if jd < 2451545.5 else 11.0,
                    "latitude_deg": 0.0 if jd < 2451545.5 else 0.1},
            "Moon": {"longitude_deg": 20.0 if jd < 2451545.5 else 21.0,
                     "latitude_deg": 0.0 if jd < 2451545.5 else 0.1},
        }

    def test_multi_body_multi_epoch_campaign_passes(self):
        result = compare_horizons_fixtures(
            self.fixtures, calculator=self.calculator,
            required_bodies=("Sun", "Moon"), minimum_epochs_per_body=2,
        )
        self.assertEqual(result["status"], "passed")
        self.assertEqual(result["fixture_count"], 2)
        self.assertEqual(result["body_count"], 2)
        self.assertTrue(result["coverage"]["complete"])

    def test_missing_required_body_fails_coverage(self):
        result = compare_horizons_fixtures(
            self.fixtures[:1], calculator=self.calculator,
            required_bodies=("Sun", "Moon"), minimum_epochs_per_body=2,
        )
        self.assertEqual(result["status"], "failed")
        self.assertFalse(result["coverage"]["complete"])

    def test_missing_fixture_metadata_is_rejected(self):
        with self.assertRaises(ValueError):
            compare_horizons_fixtures([{"target": "Sun"}], calculator=self.calculator)


if __name__ == "__main__":
    unittest.main()
