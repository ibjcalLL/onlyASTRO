"""Regression coverage for chart-derived Shadbala primitives."""
import unittest

from core.shadbala_engine import (
    EXALTATION_LONGITUDES,
    MINIMUM_RUPAS,
    NAISARGIKA_BALA_VIRUPAS,
    calculate_dig_bala_from_bhava_midpoints,
    calculate_naisargika_bala,
    calculate_uchcha_bala,
)


PLANETS = tuple(MINIMUM_RUPAS)


class ShadbalaPrimitiveRegressionTests(unittest.TestCase):
    def setUp(self):
        self.positions = {planet: EXALTATION_LONGITUDES[planet] for planet in PLANETS}
        self.midpoints = {house: (house - 1) * 30.0 for house in range(1, 13)}
        self.midpoints[10] = self.positions["Sun"]
        self.midpoints[4] = self.positions["Moon"]
        self.midpoints[10] = self.positions["Mars"]
        self.midpoints[1] = self.positions["Mercury"]
        self.midpoints[1] = self.positions["Jupiter"]
        self.midpoints[4] = self.positions["Venus"]
        self.midpoints[7] = self.positions["Saturn"]

    def test_naisargika_values_match_fixed_classical_table(self):
        result = calculate_naisargika_bala()
        for planet, expected in NAISARGIKA_BALA_VIRUPAS.items():
            self.assertAlmostEqual(result[planet]["virupas"], expected, places=4)
            self.assertAlmostEqual(result[planet]["rupas"], expected / 60.0, places=4)

    def test_uchcha_bala_is_maximum_at_exaltation(self):
        result = calculate_uchcha_bala(self.positions)
        for planet in PLANETS:
            self.assertAlmostEqual(result[planet]["virupas"], 60.0, places=4)
            self.assertAlmostEqual(result[planet]["angular_distance_from_exaltation"], 0.0)

    def test_uchcha_bala_is_zero_at_debilitation(self):
        debilitated = {
            planet: (longitude + 180.0) % 360.0
            for planet, longitude in EXALTATION_LONGITUDES.items()
        }
        result = calculate_uchcha_bala(debilitated)
        for planet in PLANETS:
            self.assertAlmostEqual(result[planet]["virupas"], 0.0, places=4)

    def test_dig_bala_is_maximum_at_each_planets_strongest_midpoint(self):
        strongest_house = {"Sun": 10, "Moon": 4, "Mars": 10, "Mercury": 1,
                           "Jupiter": 1, "Venus": 4, "Saturn": 7}
        for planet in PLANETS:
            midpoints = {house: (house - 1) * 30.0 for house in range(1, 13)}
            midpoints[strongest_house[planet]] = self.positions[planet]
            result = calculate_dig_bala_from_bhava_midpoints(self.positions, midpoints)
            self.assertAlmostEqual(result[planet]["virupas"], 60.0, places=4)
            self.assertEqual(result[planet]["method"],
                             "supplied_bhava_madhya_linear_angular_distance")

    def test_dig_bala_rejects_incomplete_bhava_midpoints(self):
        with self.assertRaises(ValueError):
            calculate_dig_bala_from_bhava_midpoints(
                self.positions, {house: 0.0 for house in range(1, 12)}
            )

    def test_dig_bala_rejects_non_finite_planet_longitude(self):
        invalid = dict(self.positions)
        invalid["Sun"] = float("nan")
        with self.assertRaises(ValueError):
            calculate_dig_bala_from_bhava_midpoints(invalid, self.midpoints)


if __name__ == "__main__":
    unittest.main()
