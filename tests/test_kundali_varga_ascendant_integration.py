"""Integration regression tests for D1/D9 and varga Ascendant output."""
import unittest
from core.divisional_charts import calculate_divisional_charts, divisional_sign


class VargaAscendantIntegrationTests(unittest.TestCase):
    def test_d1_and_d9_planet_and_ascendant_placements_are_consistent(self):
        positions = {"Sun": 12.5, "Moon": 213.25, "Mars": 298.0}
        asc = 101.75
        result = calculate_divisional_charts(
            positions, divisions=(1, 9), ascendant_longitude=asc
        )
        for division in (1, 9):
            key = f"D{division}"
            for planet, longitude in positions.items():
                self.assertEqual(result["charts"][key][planet],
                                 divisional_sign(longitude, division))
            self.assertEqual(result["ascendant_charts"][key],
                             divisional_sign(asc, division))

    def test_missing_ascendant_is_not_fabricated(self):
        result = calculate_divisional_charts({"Sun": 12.5}, divisions=(1, 9))
        self.assertIsNone(result["ascendant_charts"])


if __name__ == "__main__":
    unittest.main()
