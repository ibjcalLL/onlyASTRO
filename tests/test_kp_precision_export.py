import unittest
from datetime import datetime, timezone

from core.astro_engine import calculate_chart, julian_day
from core.kp_engine import calculate_kp_layer
from core.places import local_to_utc


class PrecisionAndKPTests(unittest.TestCase):
    def test_birth_seconds_change_julian_day(self):
        a = datetime(2000, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
        b = datetime(2000, 1, 1, 12, 0, 1, tzinfo=timezone.utc)
        self.assertAlmostEqual(julian_day(b) - julian_day(a), 1 / 86400, places=8)

    def test_local_time_accepts_seconds_and_legacy_minutes(self):
        precise = local_to_utc("2000-01-01", "12:34:56", 22.5726, 88.3639, "Kolkata, India")
        legacy = local_to_utc("2000-01-01", "12:34", 22.5726, 88.3639, "Kolkata, India")
        self.assertEqual(precise.second, 56)
        self.assertEqual(legacy.second, 0)

    def test_chart_has_planetary_and_cusp_kp_sub_lords(self):
        chart = calculate_chart(datetime(1990, 1, 1, 12, 0, 37, tzinfo=timezone.utc), 22.5726, 88.3639)
        kp = chart["systems"]["KP-inspired"]
        self.assertEqual(len(kp["cusp_lords"]), 12)
        self.assertIn("sub_lord", kp["planetary_lords"]["Moon"])
        self.assertIn("sub_sub_lord", kp["planetary_lords"]["Moon"])
        self.assertIn("Rahu", kp["planetary_lords"])
        self.assertIn("Ketu", kp["planetary_lords"])
        self.assertTrue(kp["limitations"])
        self.assertIn("boundary_sensitive", kp["second_sensitivity"])
        self.assertEqual(kp["second_sensitivity"]["checked_offsets_seconds"], [-1, 0, 1])

    def test_kp_layer_includes_five_role_ruling_planets(self):
        kp = calculate_kp_layer({"Sun": 10.0, "Moon": 20.0}, 5.0, 2451545.0)
        ruling = kp["ruling_planets"]
        self.assertEqual(ruling["roles"]["weekday_lord"], "Saturn")
        self.assertEqual(ruling["roles"]["ascendant_sign_lord"], "Mars")
        self.assertEqual(ruling["roles"]["ascendant_star_lord"], "Ketu")
        self.assertEqual(ruling["roles"]["moon_star_lord"], "Venus")
        self.assertEqual(len(ruling["unique_planets"]), len(set(ruling["unique_planets"])))
        self.assertIn("limitations", ruling)

    def test_ruling_planets_reject_non_finite_inputs(self):
        from core.kp_engine import calculate_ruling_planets
        with self.assertRaisesRegex(ValueError, "finite numbers"):
            calculate_ruling_planets(float("nan"), 5.0, 20.0)

    def test_second_boundary_comparison_tracks_ruling_planet_roles(self):
        from core.kp_engine import compare_second_boundaries
        result = compare_second_boundaries(
            {"Sun": 10.0, "Moon": 20.0},
            5.0,
            2451544.5,
            22.5726,
            88.3639,
        )
        self.assertTrue(result["boundary_sensitive"])
        weekday_changes = [
            change
            for offset in result["changes"]
            for change in offset["changes"]
            if change["item"] == "Ruling planet: weekday_lord"
        ]
        self.assertTrue(weekday_changes)

    def test_kp_layer_deterministic_and_has_significators(self):
        kp = calculate_kp_layer({"Sun": 10.0, "Moon": 20.0}, 5.0, 2451545.0)
        self.assertEqual(len(kp["cusp_lords"]), 12)
        self.assertIn("occupied_house", kp["significators"]["Sun"])

    def test_kp_subdivision_rejects_invalid_longitude_and_depth(self):
        from core.kp_engine import _division_lords
        for value in (float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                _division_lords(value)
        with self.assertRaises(TypeError):
            _division_lords(True)
        with self.assertRaises(ValueError):
            _division_lords(12.0, depth=4)


if __name__ == "__main__":
    unittest.main()
