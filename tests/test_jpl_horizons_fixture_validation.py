import unittest

from core.jpl_horizons_validation import (
    compare_horizons_fixture,
    validate_fixture_metadata,
)


def fixture():
    return {
        "source": "NASA/JPL Horizons API",
        "api_endpoint": "https://ssd.jpl.nasa.gov/api/horizons.api",
        "api_signature": {"source": "NASA/JPL Horizons API", "version": "1.3"},
        "target": "Mars",
        "target_id": "499",
        "centre": "Earth geocentre (500@399)",
        "ephemeris_type": "OBSERVER",
        "time_scale": "TT",
        "quantity": 31,
        "api_parameters": {
            "CENTER": "500@399",
            "TIME_TYPE": "TT",
            "EPHEM_TYPE": "OBSERVER",
            "QUANTITIES": "'31'",
        },
        "values": [
            {"julian_day_tt": 2458849.5, "longitude_deg": 280.0, "latitude_deg": -1.0},
            {"julian_day_tt": 2458850.5, "longitude_deg": 281.0, "latitude_deg": -1.1},
        ],
    }


class JplHorizonsFixtureValidationTests(unittest.TestCase):
    def test_requires_versioned_api_provenance_and_matching_query_conventions(self):
        self.assertIs(validate_fixture_metadata(fixture()), fixture())
        for key, value in (
            ("api_signature", {}),
            ("centre", "Sun-centred"),
            ("time_scale", "UTC"),
            ("quantity", 1),
            ("ephemeris_type", "VECTORS"),
        ):
            invalid = fixture()
            invalid[key] = value
            with self.subTest(key=key):
                with self.assertRaises(ValueError):
                    validate_fixture_metadata(invalid)

    def test_compares_every_epoch_and_reports_maximum_error(self):
        calls = []

        def calculator(jd):
            calls.append(jd)
            return {"Mars": 280.0 if len(calls) == 1 else 281.0}

        result = compare_horizons_fixture(
            fixture(), calculator=calculator, tolerance_arcsec=60.0
        )
        self.assertTrue(result["passed"])
        self.assertEqual(result["epochs_checked"], 2)
        self.assertEqual(result["max_error_arcsec"], 0.0)
        self.assertEqual(len(calls), 2)
        self.assertEqual(result["api_version"], "1.3")

    def test_reports_tolerance_failure_without_hiding_error(self):
        result = compare_horizons_fixture(
            fixture(), calculator=lambda jd: {"Mars": 282.0},
            tolerance_arcsec=60.0,
        )
        self.assertFalse(result["passed"])
        self.assertGreater(result["max_error_arcsec"], 60.0)

    def test_rejects_empty_values_and_unknown_target(self):
        invalid = fixture()
        invalid["values"] = []
        with self.assertRaises(ValueError):
            validate_fixture_metadata(invalid)
        invalid = fixture()
        invalid["target"] = "Ceres"
        with self.assertRaises(ValueError):
            validate_fixture_metadata(invalid)


if __name__ == "__main__":
    unittest.main()
