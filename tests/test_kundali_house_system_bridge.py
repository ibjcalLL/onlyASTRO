"""Tests for tropical-to-sidereal Placidus cusp and Dig Bala bridge."""
import unittest

from core.kundali_house_system_bridge import (
    calculate_placidus_dig_bala,
    tropical_cusps_to_sidereal,
)


class SiderealHouseBridgeTests(unittest.TestCase):
    def setUp(self):
        self.tropical = {house: float((house - 1) * 30) for house in range(1, 13)}

    def test_ayanamsha_is_subtracted_once_and_wraps(self):
        result = tropical_cusps_to_sidereal(self.tropical, 24.0)
        self.assertEqual(result["cusps"][1], 336.0)
        self.assertEqual(result["cusps"][2], 6.0)
        self.assertEqual(result["coordinate_frame"], "sidereal_ecliptic_longitude")

    def test_invalid_duplicate_cusps_are_rejected(self):
        invalid = dict(self.tropical)
        invalid[12] = invalid[11]
        with self.assertRaises(ValueError):
            tropical_cusps_to_sidereal(invalid, 24.0)

    def test_non_finite_ayanamsha_is_rejected(self):
        with self.assertRaises(ValueError):
            tropical_cusps_to_sidereal(self.tropical, float("nan"))

    def test_placidus_dig_bala_returns_sidereal_bhava_inputs(self):
        positions = {"Sun": 10.0, "Moon": 33.0, "Mars": 298.0,
                     "Mercury": 165.0, "Jupiter": 95.0,
                     "Venus": 357.0, "Saturn": 200.0}
        result = calculate_placidus_dig_bala(
            positions, 2451545.0, 22.5726, 88.3639, 24.0
        )
        self.assertEqual(result["house_system"], "Placidus")
        self.assertEqual(result["coordinate_frame"], "sidereal_ecliptic_longitude")
        self.assertEqual(set(result["planets"]), set(positions))
        self.assertEqual(set(result["bhava_madhyas"]), set(range(1, 13)))


if __name__ == "__main__":
    unittest.main()
