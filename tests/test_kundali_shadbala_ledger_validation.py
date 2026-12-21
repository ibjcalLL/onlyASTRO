"""Regression tests for six-component Shadbala ledger validation."""
import unittest
from core.shadbala_engine import COMPONENTS, MINIMUM_RUPAS, calculate_shadbala


class ShadbalaLedgerValidationTests(unittest.TestCase):
    def setUp(self):
        self.inputs = {
            planet: {component: 12.0 for component in COMPONENTS}
            for planet in MINIMUM_RUPAS
        }

    def test_totals_and_rupa_conversion_are_consistent(self):
        result = calculate_shadbala(self.inputs)
        self.assertEqual(result["component_names"], COMPONENTS)
        for planet in MINIMUM_RUPAS:
            row = result["planets"][planet]
            self.assertAlmostEqual(row["total_virupas"], 72.0)
            self.assertAlmostEqual(row["total_rupas"], 1.2)
            self.assertEqual(set(row["components_virupas"]), set(COMPONENTS))

    def test_negative_drik_is_permitted_but_other_negative_components_are_not(self):
        negative_drik = {p: dict(v) for p, v in self.inputs.items()}
        negative_drik["Mars"]["drik_bala"] = -5.0
        calculate_shadbala(negative_drik)
        negative_sthana = {p: dict(v) for p, v in self.inputs.items()}
        negative_sthana["Mars"]["sthana_bala"] = -0.1
        with self.assertRaises(ValueError):
            calculate_shadbala(negative_sthana)

    def test_missing_component_and_non_finite_values_are_rejected(self):
        incomplete = {p: dict(v) for p, v in self.inputs.items()}
        del incomplete["Venus"]["cheshta_bala"]
        with self.assertRaises(ValueError):
            calculate_shadbala(incomplete)
        invalid = {p: dict(v) for p, v in self.inputs.items()}
        invalid["Venus"]["drik_bala"] = float("nan")
        with self.assertRaises(ValueError):
            calculate_shadbala(invalid)


if __name__ == "__main__":
    unittest.main()
