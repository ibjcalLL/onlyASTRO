import unittest

from core.astronomy_engine_status import (
    COORDINATE_CONVENTION,
    DECLARED_ACCURACY_ARCSEC,
    engine_runtime_info,
    validate_engine_runtime,
)


class AstronomyEngineRuntimeContractTests(unittest.TestCase):
    def test_required_upstream_api_is_available(self):
        self.assertTrue(validate_engine_runtime())

    def test_runtime_metadata_discloses_accuracy_and_limitations(self):
        info = engine_runtime_info()
        self.assertEqual(info["backend"], "Astronomy Engine")
        self.assertEqual(info["package"], "astronomy-engine")
        self.assertTrue(info["version"])
        self.assertEqual(info["declared_accuracy_arcsec"], 60.0)
        self.assertEqual(info["coordinate_convention"], COORDINATE_CONVENTION)
        self.assertEqual(info["declared_accuracy_arcsec"], DECLARED_ACCURACY_ARCSEC)
        self.assertFalse(info["jpl_de_kernel"])
        self.assertEqual(
            set(info["supported_planets"]),
            {"Mercury", "Venus", "Mars", "Jupiter", "Saturn",
             "Uranus", "Neptune", "Pluto"},
        )


if __name__ == "__main__":
    unittest.main()
