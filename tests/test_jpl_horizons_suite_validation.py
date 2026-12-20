import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.validate_jpl_horizons_suite import validate_fixture_directory


def fixture(body, target_id):
    return {
        "source": "NASA/JPL Horizons API",
        "api_endpoint": "https://ssd.jpl.nasa.gov/api/horizons.api",
        "api_signature": {"source": "NASA/JPL Horizons API", "version": "1.3"},
        "target": body,
        "target_id": target_id,
        "centre": "Earth geocentre (500@399)",
        "ephemeris_type": "OBSERVER",
        "time_scale": "TT",
        "quantity": 31,
        "api_parameters": {
            "CENTER": "500@399", "TIME_TYPE": "TT",
            "EPHEM_TYPE": "OBSERVER", "QUANTITIES": "'31'",
        },
        "values": [
            {"julian_day_tt": 2458849.5, "longitude_deg": 280.0, "latitude_deg": -1.0},
            {"julian_day_tt": 2458850.5, "longitude_deg": 281.0, "latitude_deg": -1.1},
        ],
    }


class JplHorizonsSuiteValidationTests(unittest.TestCase):
    def test_validates_all_archived_body_fixtures_and_aggregates_epochs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "jpl_horizons_mars.json").write_text(json.dumps(fixture("Mars", "499")))
            (root / "jpl_horizons_venus.json").write_text(json.dumps(fixture("Venus", "299")))

            def compare(data, *, tolerance_arcsec):
                return {
                    "body": data["target"], "epochs_checked": len(data["values"]),
                    "passed": True, "max_longitude_error_arcsec": 0.0,
                    "max_latitude_error_arcsec": 0.0,
                }

            with patch("tools.validate_jpl_horizons_suite.compare_horizons_fixture", side_effect=compare):
                report = validate_fixture_directory(root)

        self.assertTrue(report["passed"])
        self.assertEqual(report["fixture_count"], 2)
        self.assertEqual(report["epochs_checked"], 4)
        self.assertEqual([item["body"] for item in report["fixtures"]], ["Mars", "Venus"])

    def test_rejects_missing_fixture_directory_and_empty_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                validate_fixture_directory(directory)
        with self.assertRaises(NotADirectoryError):
            validate_fixture_directory("/path/that/does/not/exist")

    def test_propagates_invalid_fixture_provenance(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "jpl_horizons_mars.json"
            bad = fixture("Mars", "499")
            bad["api_signature"] = {}
            path.write_text(json.dumps(bad))
            with self.assertRaises(ValueError):
                validate_fixture_directory(directory)


if __name__ == "__main__":
    unittest.main()
