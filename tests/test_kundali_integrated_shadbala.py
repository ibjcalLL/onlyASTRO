"""Integration tests for the chart-level six-component Shadbala pipeline."""
import unittest

from core.kala_bala_pipeline import COMPONENTS
from core.kundali_integrated_shadbala import calculate_integrated_shadbala
from core.kala_bala_ledger import FACTORS, PLANETS


class IntegratedShadbalaTests(unittest.TestCase):
    def setUp(self):
        self.positions = {
            "Sun": 10.0, "Moon": 33.0, "Mars": 298.0, "Mercury": 165.0,
            "Jupiter": 95.0, "Venus": 357.0, "Saturn": 200.0,
        }
        vargas = ("rasi", "hora", "drekkana", "saptamsa", "navamsa",
                  "dvadasamsa", "trimsamsa")
        self.classifications = {p: {v: "own" for v in vargas} for p in PLANETS}
        self.midpoints = {h: (h - 1) * 30.0 for h in range(1, 13)}
        labels = COMPONENTS
        self.kala = {}
        for factor in FACTORS:
            self.kala[factor] = {
                "component": labels[factor], "factor": factor,
                "convention": "integration-test-profile",
                "formula_id": "fixture.formula.v1",
                "source_reference": "test-only fixture",
                "input_provenance": "deterministic unit test",
                "planets": {p: {"virupas": 10.0, "rupas": 10.0 / 60.0} for p in PLANETS},
            }
        self.cheshta = {p: 20.0 for p in PLANETS}
        self.drik = {
            "status": "signed_drik_aspect_aggregation", "unit": "virupa",
            "classification_source": "test fixture", "strength_policy": "test fixture",
            "planets": {p: {"drik_bala_virupas": -2.0,
                            "contributions": []} for p in PLANETS},
        }
        self.kwargs = dict(
            planetary_longitudes=self.positions, ascendant_longitude=12.0,
            bhava_midpoints=self.midpoints, varga_classifications=self.classifications,
            kala_factor_calculations=self.kala, cheshta_bala_inputs=self.cheshta,
            signed_drik_result=self.drik, cheshta_convention="test-profile",
            cheshta_source_reference="test source",
            cheshta_calculation_method="external fixture",
            cheshta_motion_source_reference="test motion fixture",
        )

    def test_all_six_components_are_integrated_with_explicit_status(self):
        result = calculate_integrated_shadbala(**self.kwargs)
        self.assertEqual(result["integration_status"],
                         "complete_for_validated_upstream_component_outputs")
        self.assertEqual(set(result["planets"]), set(PLANETS))
        self.assertEqual(set(result["component_names"]), {
            "sthana_bala", "dig_bala", "kala_bala",
            "cheshta_bala", "naisargika_bala", "drik_bala",
        })
        self.assertEqual(result["planets"]["Sun"]["components_virupas"]["drik_bala"], -2.0)

    def test_partial_kala_ledger_is_rejected(self):
        self.kwargs["kala_factor_calculations"] = dict(self.kala)
        self.kwargs["kala_factor_calculations"].pop(FACTORS[-1])
        with self.assertRaises(ValueError):
            calculate_integrated_shadbala(**self.kwargs)

    def test_missing_planet_chesta_input_is_rejected(self):
        self.kwargs["cheshta_bala_inputs"] = dict(self.cheshta)
        self.kwargs["cheshta_bala_inputs"].pop("Saturn")
        with self.assertRaises(ValueError):
            calculate_integrated_shadbala(**self.kwargs)


if __name__ == "__main__":
    unittest.main()
