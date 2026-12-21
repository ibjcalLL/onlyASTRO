"""Regression tests for Kala Bala factor-ledger completeness and provenance."""
import unittest

from core.kala_bala_ledger import FACTORS, PLANETS
from core.kala_bala_pipeline import assemble_kala_bala_calculations


def factor_payload(value=10.0, convention="parashari_test"):
    return {
        "component": "Kala Bala",
        "factor": None,
        "planets": {planet: {"virupas": value, "rupas": value / 60.0} for planet in PLANETS},
        "convention": convention,
        "formula_id": "test.formula.v1",
        "source_reference": "test fixture",
        "input_provenance": "deterministic unit test",
    }


class KalaLedgerValidationTests(unittest.TestCase):
    def setUp(self):
        self.complete = {}
        labels = {
            "natonnata_bala": "Natonnata Bala",
            "paksha_bala": "Paksha Bala",
            "tribhaga_bala": "Tribhaga Bala",
            "varsha_bala": "Varsha Bala",
            "masa_bala": "Masa Bala",
            "vara_bala": "Vara Bala",
            "hora_bala": "Hora Bala",
            "ayana_bala": "Ayana Bala",
        }
        for factor in FACTORS:
            payload = factor_payload()
            payload["component"] = labels[factor]
            payload["factor"] = factor
            self.complete[factor] = payload

    def test_all_eight_factors_produce_complete_aggregate(self):
        result = assemble_kala_bala_calculations(self.complete, require_provenance=True,
                                                  require_factor_bounds=True)
        self.assertEqual(result["status"], "complete")
        self.assertEqual(set(result["included_factors"]), set(FACTORS))
        self.assertIn("aggregate", result)

    def test_missing_factor_remains_partial_not_zero(self):
        partial = dict(self.complete)
        partial.pop(FACTORS[-1])
        result = assemble_kala_bala_calculations(partial)
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["missing_factors"], [FACTORS[-1]])
        self.assertNotIn("aggregate", result)

    def test_mixed_conventions_are_rejected(self):
        mixed = dict(self.complete)
        changed = dict(mixed[FACTORS[-1]])
        changed["convention"] = "different"
        mixed[FACTORS[-1]] = changed
        with self.assertRaises(ValueError):
            assemble_kala_bala_calculations(mixed)

    def test_out_of_range_factor_is_rejected_when_bounds_required(self):
        invalid = dict(self.complete)
        payload = dict(invalid[FACTORS[0]])
        payload["planets"] = {planet: {"virupas": 61.0, "rupas": 61.0 / 60.0} for planet in PLANETS}
        invalid[FACTORS[0]] = payload
        with self.assertRaises(ValueError):
            assemble_kala_bala_calculations(invalid, require_factor_bounds=True)


if __name__ == "__main__":
    unittest.main()
