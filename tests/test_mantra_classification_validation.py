import unittest
from core.remedy_catalog import EXHAUSTIVE_MANTRA_TYPES
from core.mantra_classification_validation import validate_classification_matrix

class MantraClassificationValidationTests(unittest.TestCase):
    def test_current_matrix_has_all_twelve_unique_cells(self):
        self.assertEqual(validate_classification_matrix(EXHAUSTIVE_MANTRA_TYPES), [])

    def test_missing_cell_is_reported(self):
        errors = validate_classification_matrix(EXHAUSTIVE_MANTRA_TYPES[:-1])
        self.assertTrue(any("all twelve" in error for error in errors))

if __name__ == "__main__":
    unittest.main()
