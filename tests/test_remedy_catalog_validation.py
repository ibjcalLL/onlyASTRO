import unittest

from core.remedy_catalog import MANTRAS, YANTRAS
from core.remedy_catalog_validation import validate_catalogue


class RemedyCatalogueValidationTests(unittest.TestCase):
    def test_current_catalogues_have_no_required_field_errors(self):
        self.assertEqual(validate_catalogue(YANTRAS, MANTRAS), [])

    def test_missing_mantra_script_is_reported(self):
        item = dict(MANTRAS[0])
        item["bengali"] = "  "
        errors = validate_catalogue(YANTRAS, [item])
        self.assertTrue(any("mantra[0].bengali" in error for error in errors))

    def test_duplicate_names_are_reported_case_insensitively(self):
        item = dict(YANTRAS[0])
        item["name"] = item["name"].upper()
        errors = validate_catalogue([YANTRAS[0], item], MANTRAS)
        self.assertTrue(any("duplicated" in error for error in errors))

    def test_non_mapping_entries_are_reported_without_crashing(self):
        self.assertTrue(validate_catalogue([None], []))


if __name__ == "__main__":
    unittest.main()
