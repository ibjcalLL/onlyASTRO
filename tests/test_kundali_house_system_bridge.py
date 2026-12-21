"""Tests for tropical-to-sidereal Placidus cusp and Dig Bala bridge."""
import unittest

from core.kundali_house_system_bridge import (
    calculate_placidus_dig_bala,
    placidus_sidereal_bhava_madhyas,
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


    def test_placidus_cusps_form_one_valid_cycle_and_preserve_opposites(self):
        from core.kundali_house_geometry import validate_house_cusps
        result = placidus_sidereal_bhava_madhyas(
            2451545.0, 22.5726, 88.3639, 24.0
        )
        cusps = result["cusps"]
        geometry = validate_house_cusps([cusps[h] for h in range(1, 13)])
        self.assertTrue(geometry["valid"], geometry["errors"])
        for first, opposite in ((1, 7), (2, 8), (3, 9), (4, 10), (5, 11), (6, 12)):
            separation = (cusps[opposite] - cusps[first]) % 360.0
            self.assertAlmostEqual(separation, 180.0, places=6)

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
