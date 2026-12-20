import unittest
from core.report_forecast_provenance import build_forecast_provenance, validate_forecast_provenance

class ForecastProvenanceTests(unittest.TestCase):
    def test_complete_method_note_is_structured(self):
        note = build_forecast_provenance(engine="Astronomy Engine", zodiac="sidereal", ayanamsa="Lahiri", time_basis="UTC", sampling="monthly", limitations="approximate model")
        self.assertTrue(validate_forecast_provenance(note))
    def test_missing_limitation_is_rejected(self):
        with self.assertRaises(ValueError):
            build_forecast_provenance(engine="engine", zodiac="sidereal", ayanamsa="Lahiri", time_basis="UTC", sampling="monthly", limitations=" ")
