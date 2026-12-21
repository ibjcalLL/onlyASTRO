"""Boundary regression tests for Dig Bala from supplied bhava midpoints."""
import unittest

from core.shadbala_engine import (
    DIG_BALA_STRONGEST_HOUSE,
    calculate_dig_bala_from_bhava_midpoints,
)

PLANETS = tuple(DIG_BALA_STRONGEST_HOUSE)


class DigBalaBhavaBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.positions = {planet: 0.0 for planet in PLANETS}
        self.midpoints = {house: 0.0 for house in range(1, 13)}

    def test_each_planet_reaches_sixty_at_its_strongest_midpoint(self):
        for planet, house in DIG_BALA_STRONGEST_HOUSE.items():
            midpoints = dict(self.midpoints)
            midpoints[house] = self.positions[planet]
            result = calculate_dig_bala_from_bhava_midpoints(self.positions, midpoints)
            self.assertAlmostEqual(result[planet]["virupas"], 60.0)
            self.assertEqual(result[planet]["strongest_house"], house)

    def test_opposite_midpoint_produces_zero(self):
        for planet, house in DIG_BALA_STRONGEST_HOUSE.items():
            midpoints = dict(self.midpoints)
            midpoints[house] = 180.0
            positions = dict(self.positions)
            positions[planet] = 0.0
            result = calculate_dig_bala_from_bhava_midpoints(positions, midpoints)
            self.assertAlmostEqual(result[planet]["virupas"], 0.0)

    def test_midpoint_values_are_normalized_across_zero_degrees(self):
        positions = dict(self.positions)
        positions["Sun"] = 359.0
        midpoints = dict(self.midpoints)
        midpoints[10] = -1.0
        result = calculate_dig_bala_from_bhava_midpoints(positions, midpoints)
        self.assertAlmostEqual(result["Sun"]["virupas"], 60.0)

    def test_non_finite_midpoint_is_rejected(self):
        midpoints = dict(self.midpoints)
        midpoints[10] = float("inf")
        with self.assertRaises(ValueError):
            calculate_dig_bala_from_bhava_midpoints(self.positions, midpoints)


if __name__ == "__main__":
    unittest.main()
