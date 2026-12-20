import unittest

from tools.capture_jpl_horizons_fixture import build_parameters, parse_horizons_result


class JPLHorizonsCaptureToolTests(unittest.TestCase):
    def test_query_is_explicit_about_observer_centre_time_and_frame_quantity(self):
        params = build_parameters("499", "2016-10-25", "2016-10-28", "1d")
        self.assertEqual(params["CENTER"], "500@399")
        self.assertEqual(params["TIME_TYPE"], "TT")
        self.assertEqual(params["EPHEM_TYPE"], "OBSERVER")
        self.assertEqual(params["QUANTITIES"], "'31'")
        self.assertEqual(params["REF_SYSTEM"], None) if "REF_SYSTEM" in params else None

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

    def test_rejects_missing_or_invalid_data_block(self):
        for response in ("no table", "$$SOE\nnot numeric\n$$EOE"):
            with self.subTest(response=response):
                with self.assertRaises(ValueError):
                    parse_horizons_result(response)


if __name__ == "__main__":
    unittest.main()
