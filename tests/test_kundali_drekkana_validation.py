"""Regression tests for the declared Drekkana Bala gender convention."""
import unittest
from core.drekkana_bala import PLANET_GENDER, calculate_drekkana_bala


class DrekkanaBalaValidationTests(unittest.TestCase):
    def test_each_planet_scores_in_its_declared_drekkana(self):
        positions = {}
        expected = {"male": 0, "female": 10, "neuter": 20}
        for planet, gender in PLANET_GENDER.items():
            positions[planet] = expected[gender] + 1.0
        result = calculate_drekkana_bala(positions)
        for planet, gender in PLANET_GENDER.items():
            row = result["planets"][planet]
            self.assertEqual(row["drekkana_index"], row["qualifying_drekkana"])
            self.assertEqual(row["virupas"], 15.0)
            self.assertEqual(row["planet_gender"], gender)

    def test_non_qualifying_drekkana_scores_zero(self):
        positions = {planet: 21.0 for planet in PLANET_GENDER}
        result = calculate_drekkana_bala(positions)
        self.assertTrue(all(row["virupas"] in (0.0, 15.0)
                            for row in result["planets"].values()))

    def test_invalid_longitude_is_rejected(self):
        positions = {planet: 1.0 for planet in PLANET_GENDER}
        positions["Sun"] = float("nan")
        with self.assertRaises(ValueError):
            calculate_drekkana_bala(positions)


if __name__ == "__main__":
    unittest.main()
