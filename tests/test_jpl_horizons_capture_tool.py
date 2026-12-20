import io
import json
import unittest
from unittest.mock import patch

from tools.capture_jpl_horizons_fixture import (
    build_parameters,
    capture_fixture,
    parse_horizons_result,
)


class JPLHorizonsCaptureToolTests(unittest.TestCase):
    def test_query_is_explicit_about_observer_centre_time_and_frame_quantity(self):
        params = build_parameters("499", "2016-10-25", "2016-10-28", "1d")
        self.assertEqual(params["CENTER"], "500@399")
        self.assertEqual(params["TIME_TYPE"], "TT")
        self.assertEqual(params["EPHEM_TYPE"], "OBSERVER")
        self.assertEqual(params["QUANTITIES"], "'31'")
        self.assertNotIn("REF_SYSTEM", params)

    def test_parses_horizons_csv_data_block(self):
        response = """header
$$SOE
2457686.500000000, , , 288.970070900, -2.052505400
2457687.500000000, , , 289.683295500, -2.036532200
$$EOE
footer"""
        values = parse_horizons_result(response)
        self.assertEqual(len(values), 2)
        self.assertAlmostEqual(values[0]["longitude_deg"], 288.9700709)
        self.assertAlmostEqual(values[1]["latitude_deg"], -2.0365322)

    def test_capture_preserves_versioned_api_signature(self):
        payload = {
            "signature": {"version": "1.3", "source": "NASA/JPL Horizons API"},
            "result": "$$SOE\n2458849.5, , , 280.0, -1.0\n$$EOE",
        }
        with patch(
            "tools.capture_jpl_horizons_fixture.urllib.request.urlopen",
            return_value=io.BytesIO(json.dumps(payload).encode("utf-8")),
        ):
            fixture = capture_fixture("499", "Mars", "2020-01-01", "2020-01-02", "1d")
        self.assertEqual(fixture["api_signature"], payload["signature"])

    def test_capture_rejects_missing_api_signature(self):
        payload = {"result": "$$SOE\n2458849.5, , , 280.0, -1.0\n$$EOE"}
        with patch(
            "tools.capture_jpl_horizons_fixture.urllib.request.urlopen",
            return_value=io.BytesIO(json.dumps(payload).encode("utf-8")),
        ):
            with self.assertRaises(RuntimeError):
                capture_fixture("499", "Mars", "2020-01-01", "2020-01-02", "1d")

    def test_rejects_missing_or_invalid_data_block(self):
        for response in ("no table", "$$SOE\nnot numeric\n$$EOE"):
            with self.subTest(response=response):
                with self.assertRaises(ValueError):
                    parse_horizons_result(response)


if __name__ == "__main__":
    unittest.main()
