"""Regression tests for Saptavargaja Bala dignity aggregation."""
import unittest
from core.saptavargaja_bala import DIGNITY_VIRUPAS, VARGAS, CLASSICAL_PLANETS, calculate_saptavargaja_bala


class SaptavargajaValidationTests(unittest.TestCase):
    def setUp(self):
        self.inputs = {p: {v: "own" for v in VARGAS} for p in CLASSICAL_PLANETS}

    def test_seven_varga_scores_sum_to_expected_total(self):
        result = calculate_saptavargaja_bala(self.inputs)
        for planet in CLASSICAL_PLANETS:
            row = result["planets"][planet]
            self.assertAlmostEqual(row["total_virupas"], 7 * DIGNITY_VIRUPAS["own"])
            self.assertAlmostEqual(row["total_rupas"], row["total_virupas"] / 60.0)
            self.assertEqual(row["maximum_virupas"], 315.0)

    def test_all_dignity_levels_are_accepted_and_scored(self):
        labels = tuple(DIGNITY_VIRUPAS)
        for planet in CLASSICAL_PLANETS:
            for index, varga in enumerate(VARGAS):
                self.inputs[planet][varga] = labels[index % len(labels)]
        result = calculate_saptavargaja_bala(self.inputs)
        self.assertEqual(result["status"], "classified_input_aggregation")

    def test_missing_or_unknown_varga_is_rejected(self):
        incomplete = {p: dict(v) for p, v in self.inputs.items()}
        del incomplete["Moon"]["hora"]
        with self.assertRaises(ValueError):
            calculate_saptavargaja_bala(incomplete)
        invalid = {p: dict(v) for p, v in self.inputs.items()}
        invalid["Moon"]["hora"] = "super_friend"
        with self.assertRaises(ValueError):
            calculate_saptavargaja_bala(invalid)


if __name__ == "__main__":
    unittest.main()
