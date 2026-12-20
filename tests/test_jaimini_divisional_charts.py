import unittest

from core.jaimini_engine import (
    argala_from_sign, calculate_jaimini_layer, chara_dasha_sequence,
    chara_karakas, sign_aspects,
)
from core.divisional_charts import calculate_divisional_charts, divisional_sign


class JaiminiEngineTests(unittest.TestCase):
    def setUp(self):
        self.positions = {
            "Sun": 12.0, "Moon": 48.0, "Mars": 93.0, "Mercury": 121.0,
            "Jupiter": 166.0, "Venus": 207.0, "Saturn": 251.0, "Rahu": 318.0,
        }

    def test_chara_karaka_schemes_have_seven_and_eight_roles(self):
        self.assertEqual(len(chara_karakas(self.positions, False)), 7)
        eight = chara_karakas(self.positions, True)
        self.assertEqual(len(eight), 8)
        self.assertEqual(eight[0]["karaka"], "Atmakaraka")
        self.assertEqual(eight[-1]["karaka"], "PitruKaraka")

    def test_rahu_uses_reverse_degree(self):
        row = next(x for x in chara_karakas(self.positions, True) if x["planet"] == "Rahu")
        self.assertAlmostEqual(row["degree_in_sign"], 12.0)

    def test_partial_karaka_inputs_are_rejected_instead_of_shifting_roles(self):
        partial = dict(self.positions)
        del partial["Mars"]
        with self.assertRaisesRegex(ValueError, "Mars"):
            chara_karakas(partial, include_rahu=False)

    def test_invalid_karaka_scheme_flag_is_rejected(self):
        with self.assertRaises(TypeError):
            chara_karakas(self.positions, include_rahu=1)

    def test_karaka_tie_break_order_is_exposed(self):
        tied = dict(self.positions)
        tied["Sun"] = 10.0
        tied["Moon"] = 40.0
        rows = chara_karakas(tied, include_rahu=False)
        sun = next(row for row in rows if row["planet"] == "Sun")
        moon = next(row for row in rows if row["planet"] == "Moon")
        self.assertEqual(sun["degree_in_sign"], moon["degree_in_sign"])
        self.assertLess(sun["tie_break_order"], moon["tie_break_order"])

    def test_jaimini_sign_aspects(self):
        self.assertEqual(set(sign_aspects(0)), {4, 7, 10})
        self.assertEqual(set(sign_aspects(1)), {3, 6, 9})
        self.assertEqual(set(sign_aspects(2)), {5, 8, 11})

    def test_argala_has_four_intervention_pairs(self):
        self.assertEqual(len(argala_from_sign(self.positions, 0)), 4)

    def test_chara_dasha_is_twelve_periods(self):
        result = chara_dasha_sequence(0, self.positions)
        self.assertEqual(len(result["periods"]), 12)
        self.assertIn(result["direction"], ("forward", "reverse"))

    def test_chara_dasha_periods_include_cumulative_timeline_offsets(self):
        result = chara_dasha_sequence(0, {"Mars": 30.0}, count=3)
        periods = result["periods"]
        self.assertEqual(periods[0]["period_start_year"], 0)
        self.assertEqual(periods[0]["period_end_year"], periods[0]["duration_years"])
        self.assertEqual(periods[1]["period_start_year"], periods[0]["period_end_year"])
        self.assertEqual(periods[2]["period_start_year"], periods[1]["period_end_year"])
        self.assertEqual(result["total_duration_years"], periods[-1]["period_end_year"])
        self.assertIn("not calendar dates", result["timeline_note"])

    def test_chara_dasha_counts_sign_to_lord_inclusively(self):
        result = chara_dasha_sequence(0, {"Mars": 30.0})
        self.assertEqual(result["periods"][0]["duration_years"], 2)

    def test_chara_dasha_same_sign_lord_gets_twelve_years(self):
        result = chara_dasha_sequence(0, {"Mars": 10.0})
        self.assertEqual(result["periods"][0]["duration_years"], 12)

    def test_chara_dasha_rejects_fractional_period_parameters(self):
        with self.assertRaises(TypeError):
            chara_dasha_sequence(0, self.positions, count=2.5)
        with self.assertRaises(TypeError):
            chara_dasha_sequence(0, self.positions, start_year=1.5)

    def test_full_layer_exposes_seven_and_eight_karaka_options(self):
        result = calculate_jaimini_layer(self.positions, 10.0)
        self.assertEqual(len(result["chara_karakas_7"]), 7)
        self.assertEqual(len(result["chara_karakas_8"]), 8)
        self.assertTrue(result["rashi_aspects"])


class DivisionalChartTests(unittest.TestCase):
    def test_d1_preserves_rashi(self):
        expected = ("Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
                    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces")
        for lon in (0, 29.9, 30, 359.9):
            self.assertEqual(divisional_sign(lon, 1), expected[int(lon // 30)])

    def test_d9_first_segment_starts_by_modality(self):
        self.assertEqual(divisional_sign(0.0, 9), "Aries")
        self.assertEqual(divisional_sign(30.0, 9), "Capricorn")
        self.assertEqual(divisional_sign(60.0, 9), "Libra")

    def test_d30_uses_unequal_segments(self):
        self.assertEqual(divisional_sign(4.9, 30), "Aries")
        self.assertEqual(divisional_sign(5.1, 30), "Aquarius")
        self.assertEqual(divisional_sign(30.1, 30), "Taurus")

    def test_all_supported_vargas_are_returned(self):
        result = calculate_divisional_charts({"Sun": 12.0, "Moon": 45.0})
        self.assertEqual(len(result["charts"]), 16)
        self.assertEqual(result["charts"]["D9"]["Sun"], divisional_sign(12.0, 9))

    def test_d40_odd_and_even_sign_origins(self):
        self.assertEqual(divisional_sign(0.0, 40), "Aries")
        self.assertEqual(divisional_sign(30.0, 40), "Libra")

    def test_d60_odd_and_even_sign_origins(self):
        self.assertEqual(divisional_sign(0.0, 60), "Aries")
        self.assertEqual(divisional_sign(30.0, 60), "Libra")

    def test_invalid_division_rejected(self):
        with self.assertRaises(ValueError):
            divisional_sign(12.0, 8)

    def test_rashi_aspects_reject_invalid_sign_indices(self):
        from core.jaimini_engine import sign_aspects
        for value in (-1, 12, 1.5, True, "3"):
            with self.subTest(value=value):
                with self.assertRaises((TypeError, ValueError)):
                    sign_aspects(value)


if __name__ == "__main__":
    unittest.main()
