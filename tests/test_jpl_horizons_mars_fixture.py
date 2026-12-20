import json
import unittest
from pathlib import Path

from core.ephemeris_validation import compare_longitude
from core.precision_ephemeris import planetary_longitudes, tt_to_utc_julian_day


FIXTURE = Path(__file__).parent / "fixtures" / "jpl_horizons_mars_2016.json"


class JPLHorizonsMarsFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_fixture_has_reproducible_provenance(self):
        self.assertEqual(self.reference["target_id"], "499")
        self.assertEqual(self.reference["centre"], "Earth geocentre (500@399)")
        self.assertEqual(self.reference["time_scale"], "TT")
        self.assertEqual(self.reference["quantity"], 31)
        self.assertIn("api_parameters", self.reference)
        self.assertEqual(len(self.reference["values"]), 3)

    def test_mars_longitude_against_published_horizons_values(self):
        # The app's JD input convention is UTC≈UT1; the fixture epochs are TT.
        # At these modern epochs the scale offset is small but is included in
        # the deliberately conservative one-arcminute tolerance.
        for case in self.reference["values"]:
            with self.subTest(jd=case["julian_day_tt"]):
                # Horizons fixture epochs are TT; convert to the adapter's UTC≈UT1 input convention.\n                utc_jd = tt_to_utc_julian_day(case["julian_day_tt"])\n                actual = planetary_longitudes(utc_jd)["Mars"]
                comparison = compare_longitude(
                    actual,
                    {
                        "body": "Mars",
                        "julian_day": case["julian_day_tt"],
                        "longitude_deg": case["longitude_deg"],
                        "tolerance_arcsec": self.reference["tolerance_arcsec"],
                    },
                )
                self.assertLessEqual(
                    comparison["difference_arcsec"],
                    comparison["tolerance_arcsec"],
                )


if __name__ == "__main__":
    unittest.main()
