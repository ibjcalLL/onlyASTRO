"""Regression tests for the five-subcomponent Sthana Bala aggregation."""
import unittest

from core.shadbala_engine import (
    EXALTATION_LONGITUDES,
    calculate_sthana_bala,
)

PLANETS = tuple(EXALTATION_LONGITUDES)
VARGAS = ("rasi", "hora", "drekkana", "saptamsa", "navamsa", "dvadasamsa", "trimsamsa")


class SthanaBalaValidationTests(unittest.TestCase):
    def setUp(self):
        self.positions = dict(EXALTATION_LONGITUDES)
        self.classifications = {
            planet: {varga: "own" for varga in VARGAS}
            for planet in PLANETS
        }

    def test_all_five_subcomponents_are_reported(self):
        result = calculate_sthana_bala(self.positions, 0.0, self.classifications)
        self.assertEqual(result["status"], "complete_for_supplied_varga_classifications")
        self.assertEqual(
            set(result["included_subcomponents"]),
            {"uchcha_bala", "saptavargaja_bala", "ojhayugma_bala",
             "kendradi_bala", "drekkana_bala"},
        )
        for planet in PLANETS:
            row = result["planets"][planet]
            self.assertTrue(row["complete"])
            self.assertEqual(set(row["components_virupas"]), set(result["included_subcomponents"]))
            self.assertAlmostEqual(row["total_rupas"], row["total_virupas"] / 60.0, places=4)

    def test_missing_varga_classification_is_rejected(self):
        incomplete = {p: dict(v) for p, v in self.classifications.items()}
        del incomplete["Sun"]["navamsa"]
        with self.assertRaises(ValueError):
            calculate_sthana_bala(self.positions, 0.0, incomplete)

    def test_unsupported_planet_is_rejected_by_varga_input(self):
        invalid = {p: dict(v) for p, v in self.classifications.items()}
        invalid["Rahu"] = {v: "own" for v in VARGAS}
        with self.assertRaises(ValueError):
            calculate_sthana_bala(self.positions, 0.0, invalid)


if __name__ == "__main__":
    unittest.main()
