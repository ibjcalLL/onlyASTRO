import unittest

from core.kundali_varga_longitude_validation import (
    validate_varga_inputs, validate_varga_sign_map,
)


class VargaLongitudeValidationTests(unittest.TestCase):
    def test_normalizes_longitudes_and_preserves_requested_factors(self):
        result = validate_varga_inputs({"Sun": 361, "Moon": -1}, (1, 9, 60))
        self.assertEqual(result["positions"], {"Sun": 1.0, "Moon": 359.0})
        self.assertEqual(result["divisional_factors"], (1, 9, 60))

    def test_rejects_non_finite_and_boolean_longitudes(self):
        for value in (True, float("nan"), float("inf")):
            with self.subTest(value=value), self.assertRaises((ValueError, TypeError)):
                validate_varga_inputs({"Sun": value})

    def test_rejects_unsupported_or_duplicate_vargas(self):
        with self.assertRaises(ValueError):
            validate_varga_inputs({"Sun": 1}, (1, 8, 9))
        with self.assertRaises(ValueError):
            validate_varga_inputs({"Sun": 1}, (1, 9, 9))

    def test_sign_map_coverage_and_range(self):
        self.assertEqual(validate_varga_sign_map({"Sun": 0}, ["Sun"]), {"Sun": 0})
        with self.assertRaises(ValueError):
            validate_varga_sign_map({"Sun": 12})
        with self.assertRaises(ValueError):
            validate_varga_sign_map({"Sun": 0}, ["Moon"])


if __name__ == "__main__":
    unittest.main()
