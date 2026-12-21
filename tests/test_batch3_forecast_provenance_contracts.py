import unittest
from core.report_forecast_provenance import build_forecast_provenance, validate_forecast_provenance, REQUIRED_FIELDS

class ForecastProvenanceContractTests(unittest.TestCase):
    def test_complete_provenance_is_normalized(self):
        values={key:"  documented  " for key in REQUIRED_FIELDS}
        result=build_forecast_provenance(**values)
        self.assertTrue(validate_forecast_provenance(result))
        self.assertTrue(all(value=="documented" for value in result.values()))
    def test_empty_required_field_is_rejected(self):
        values={key:"documented" for key in REQUIRED_FIELDS}; values["sampling"]=" "
        with self.assertRaisesRegex(ValueError,"sampling"):
            build_forecast_provenance(**values)
    def test_non_mapping_is_not_valid_provenance(self):
        self.assertFalse(validate_forecast_provenance(None))

if __name__=="__main__": unittest.main()
