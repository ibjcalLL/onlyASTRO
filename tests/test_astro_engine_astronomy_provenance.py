import unittest
from datetime import datetime, timezone

from core.astro_engine import calculate_chart


class ChartAstronomyProvenanceTests(unittest.TestCase):
    def test_calculated_chart_exposes_raw_coordinates_and_runtime_provenance(self):
        chart = calculate_chart(
            datetime(2000, 1, 1, 12, tzinfo=timezone.utc),
            22.5726,
            88.3639,
        )
        astronomy = chart["astronomy"]
        self.assertEqual(astronomy["backend"], "Astronomy Engine")
        self.assertEqual(astronomy["package"], "astronomy-engine")
        self.assertTrue(astronomy["version"])
        self.assertEqual(
            astronomy["coordinate_convention"],
            "apparent geocentric ecliptic-of-date",
        )
        self.assertEqual(astronomy["julian_day_utc"], chart["julian_day"])
        self.assertIn("Sun", astronomy["positions"])
        self.assertIn("latitude_deg", astronomy["positions"]["Moon"])
        self.assertAlmostEqual(
            chart["systems"]["Western (Tropical)"]["positions"]["Sun"],
            astronomy["positions"]["Sun"]["longitude_deg"],
            places=10,
        )
        self.assertIn("UTC is used as the UT1 proxy", astronomy["time_scale_note"])

    def test_raw_astronomy_and_sidereal_positions_remain_distinct(self):
        chart = calculate_chart(
            datetime(2000, 1, 1, 12, tzinfo=timezone.utc),
            22.5726,
            88.3639,
        )
        tropical = chart["astronomy"]["positions"]["Sun"]["longitude_deg"]
        sidereal = chart["systems"]["Vedic (Sidereal)"]["positions"]["Sun"]
        self.assertNotAlmostEqual(tropical, sidereal, places=2)

    def test_sidereal_positions_are_tropical_coordinates_minus_chart_ayanamsa(self):
        chart = calculate_chart(
            datetime(2000,  1, 1, 12, tzinfo=timezone.utc),
            22.5726,
            88.3639,
        )
        ayanamsa = chart["ayanamsa"]
        raw = chart["astronomy"]["positions"]
        tropical = chart["systems"]["Western (Tropical)"]["positions"]
        sidereal = chart["systems"]["Vedic (Sidereal)"]["positions"]
        self.assertEqual(set(raw), set(tropical))
        self.assertEqual(set(tropical), set(sidereal))
        for body in raw:
            self.assertAlmostEqual(
                tropical[body], raw[body]["longitude_deg"], places=10
            )
            expected_sidereal = (raw[body]["longitude_deg"] - ayanamsa) % 360.0
            self.assertAlmostEqual(sidereal[body], expected_sidereal, places=6)
            self.assertGreaterEqual(raw[body]["latitude_deg"], -90.0)
            self.assertLessEqual(raw[body]["latitude_deg"], 90.0)

    def test_coordinate_provenance_declares_the_same_ecliptic_convention(self):
        chart = calculate_chart(
            datetime(2000, 1, 1, 12, tzinfo=timezone.utc),
            22.5726,
            88.3639,
        )
        astronomy = chart["astronomy"]
        self.assertEqual(
            astronomy["coordinate_convention"],
            "apparent geocentric ecliptic-of-date",
        )
        self.assertEqual(astronomy["julian_day_utc"], chart["julian_day"])
        self.assertIn("DUT1 defaulting to zero", astronomy["time_scale_note"])


if __name__ == "__main__":
    unittest.main()
