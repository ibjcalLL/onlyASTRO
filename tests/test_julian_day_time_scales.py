"""Validation of Julian Day time-scale conversion helpers."""
import math
import unittest
from unittest.mock import patch

from core.precision_ephemeris import (
    delta_t_seconds,
    terrestrial_julian_day,
    tt_to_utc_julian_day,
    utc_to_tt_julian_day,
)


class JulianDayTimeScaleTests(unittest.TestCase):
    def test_delta_t_model_receives_days_from_j2000_and_returns_seconds(self):
        with patch("core.precision_ephemeris.astronomy.DeltaT_EspenakMeeus", return_value=64.0) as model:
            self.assertEqual(delta_t_seconds(2451545.0), 64.0)
            model.assert_called_once_with(0.0)

    def test_utc_to_tt_adds_delta_t_in_days(self):
        with patch("core.precision_ephemeris.astronomy.DeltaT_EspenakMeeus", return_value=64.0):
            result = utc_to_tt_julian_day(2451545.0)
        self.assertAlmostEqual(result - 2451545.0, 64.0 / 86400.0, places=12)

    def test_tt_to_utc_inverts_constant_delta_t(self):
        with patch("core.precision_ephemeris.astronomy.DeltaT_EspenakMeeus", return_value=64.0):
            tt = utc_to_tt_julian_day(2451545.0)
            utc = tt_to_utc_julian_day(tt)
        self.assertAlmostEqual(utc, 2451545.0, places=10)

    def test_terrestrial_julian_day_remains_backward_compatible(self):
        with patch("core.precision_ephemeris.astronomy.DeltaT_EspenakMeeus", return_value=64.0):
            self.assertEqual(
                terrestrial_julian_day(2451545.0),
                utc_to_tt_julian_day(2451545.0),
            )

    def test_invalid_delta_t_model_results_are_rejected(self):
        for invalid in (float("nan"), float("inf"), float("-inf"), True, "64"):
            with self.subTest(value=invalid):
                with patch("core.precision_ephemeris.astronomy.DeltaT_EspenakMeeus", return_value=invalid):
                    with self.assertRaises(ArithmeticError):
                        delta_t_seconds(2451545.0)

    def test_invalid_iteration_count_is_rejected(self):
        for invalid in (True, 1.5, "5"):
            with self.subTest(value=invalid):
                with self.assertRaises(TypeError):
                    tt_to_utc_julian_day(2451545.0, iterations=invalid)
        for invalid in (0, 21):
            with self.subTest(value=invalid):
                with self.assertRaises(ValueError):
                    tt_to_utc_julian_day(2451545.0, iterations=invalid)

    def test_round_trip_is_finite_with_real_delta_t_model(self):
        utc_jd = 2460676.5
        tt_jd = utc_to_tt_julian_day(utc_jd)
        recovered_utc = tt_to_utc_julian_day(tt_jd)
        self.assertTrue(math.isfinite(tt_jd))
        self.assertTrue(math.isfinite(recovered_utc))
        self.assertAlmostEqual(recovered_utc, utc_jd, places=8)


if __name__ == "__main__":
    unittest.main()
